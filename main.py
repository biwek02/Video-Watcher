import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import sqlite3, time, threading, queue, random
from playback import Playback
import cv2
from PIL import Image, ImageTk

class Agent:
    def __init__(self, root):
        self.root=root; root.title('Video Watcher'); root.geometry('850x700')
        self.files=[]; self.index=0; self.cap=None; self.running=False; self.token=0; self.pending=False; self.model=None; self.results=queue.Queue(); self.lock=threading.Lock()
        self.db=sqlite3.connect(Path(__file__).with_name('memory.db'))
        self.db.execute('CREATE TABLE IF NOT EXISTS history (video TEXT, topic TEXT, score REAL, decision TEXT, timestamp TEXT DEFAULT CURRENT_TIMESTAMP)')
        self.plan=Playback(); self.repeat=tk.StringVar(value='1'); self.rounds=tk.StringVar(value='1'); self.speed=tk.StringVar(value='1'); self.mode=tk.StringVar(value='AI decision'); self.shuffle=tk.BooleanVar(value=False); self.cached=None
        self.interests=tk.StringVar(value='technology, computers, education')
        tk.Label(root,text='Video Watcher',font=('Arial',22,'bold')).pack(pady=8)
        tk.Label(root,text='Preferred topics (comma separated)').pack()
        tk.Entry(root,textvariable=self.interests,width=75).pack(pady=4)
        settings=tk.Frame(root); settings.pack(pady=5)
        for label,var in [('Plays per video',self.repeat),('Feed rounds',self.rounds)]:
            tk.Label(settings,text=label).pack(side='left'); tk.Spinbox(settings,from_=1,to=10000,textvariable=var,width=6).pack(side='left',padx=4)
        tk.OptionMenu(settings,self.speed,'0.5','1','1.5','2').pack(side='left')
        tk.OptionMenu(settings,self.mode,'AI decision','Watch all').pack(side='left')
        tk.Checkbutton(settings,text='Shuffle',variable=self.shuffle).pack(side='left')
        bar=tk.Frame(root); bar.pack(pady=6)
        for name,fn in [('Choose videos',self.choose),('Start',self.start),('Stop',self.stop),('Next',self.next),('History',self.history)]: tk.Button(bar,text=name,command=fn).pack(side='left',padx=4)
        self.screen=tk.Label(root,bg='black'); self.screen.pack(fill='both',expand=True,padx=12,pady=8)
        self.status=tk.StringVar(value='Choose a folder containing videos.'); tk.Label(root,textvariable=self.status,wraplength=800).pack(pady=8)
        root.protocol('WM_DELETE_WINDOW',self.close); root.after(100,self.poll)
    def choose(self):
        folder=filedialog.askdirectory()
        if not folder:return
        self.stop(); self.files=sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in {'.mp4','.mov','.avi','.mkv','.webm'}); self.index=0
        self.status.set(f'{len(self.files)} videos loaded. Press Start.')
    def start(self):
        if self.running:return
        if not self.files: messagebox.showinfo('Videos','Choose a folder with videos first.'); return
        try:
            repeats,rounds=int(self.repeat.get()),int(self.rounds.get())
            if not (1<=repeats<=10000 and 1<=rounds<=10000):raise ValueError()
        except ValueError:
            messagebox.showerror('Settings','Enter whole numbers from 1 to 10000.'); return
        self.plan=Playback(repeats,rounds); self.index=0; self.cached=None
        self.session_mode=self.mode.get(); self.session_speed=float(self.speed.get())
        if self.shuffle.get():random.shuffle(self.files)
        self.running=True; self.open()
    def stop(self):
        self.running=False; self.token+=1
        if self.cap:self.cap.release(); self.cap=None
        self.status.set('Stopped')
    def next(self):
        if not self.running:return
        self.advance(False)
    def advance(self, repeat=True):
        if not self.running:return
        old=self.plan.index
        if not self.plan.advance(len(self.files),repeat):
            self.stop(); self.status.set('All rounds completed.'); return
        self.index=self.plan.index
        if self.plan.play==1:self.cached=None
        self.open()
    def open(self):
        self.token+=1; self.pending=False; self.analyzed=(self.session_mode=='Watch all' or self.cached is not None); self.frames=[]; self.count=0
        if self.cap:self.cap.release()
        self.cap=None
        while self.index<len(self.files):
            self.cap=cv2.VideoCapture(str(self.files[self.index]))
            if self.cap.isOpened():break
            self.cap.release(); self.cap=None; self.index+=1; self.plan.index=self.index; self.plan.play=1; self.cached=None; self.analyzed=(self.session_mode=='Watch all')
        if self.index>=len(self.files):self.stop(); self.status.set('All videos reviewed.'); self.index=0; return
        fps=self.cap.get(cv2.CAP_PROP_FPS); self.fps=fps if 1<=fps<=120 else 25
        self.status.set(f'Watching {self.files[self.index].name} | Play {self.plan.play}/{self.plan.repeats} | Round {self.plan.round}/{self.plan.rounds}'); self.tick(self.token)
    def tick(self,token):
        if not self.running or token!=self.token:return
        if self.pending:return
        ok,frame=self.cap.read()
        if not ok:
            if not self.analyzed and self.frames:self.analyze(token); return
            self.advance(); return
        self.count+=1
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB); im=Image.fromarray(rgb); im.thumbnail((800,480)); self.photo=ImageTk.PhotoImage(im); self.screen.configure(image=self.photo)
        if not self.analyzed and (self.count==1 or self.count%max(1,int(self.fps))==0):self.frames.append(im.copy())
        if not self.analyzed and self.count>=self.fps*3:self.analyze(token); return
        self.root.after(max(1,int(1000/self.fps/self.session_speed)),lambda:self.tick(token))
    def analyze(self,token):
        self.pending=True; self.analyzed=True; frames=list(self.frames); topics=[x.strip() for x in self.interests.get().split(',') if x.strip()] or ['education']; self.status.set('Analyzing frames (first run downloads model weights)...')
        def work():
            try:
                with self.lock:
                    import torch
                    from transformers import CLIPModel, CLIPProcessor
                    if self.model is None:
                        self.model=CLIPModel.from_pretrained('openai/clip-vit-base-patch32'); self.processor=CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32'); self.model.eval()
                    labels=topics+['unrelated entertainment','random scenery','unrelated everyday activity']
                    inputs=self.processor(text=[f'a video about {x}' for x in labels],images=frames,return_tensors='pt',padding=True)
                    with torch.no_grad(): scores=self.model(**inputs).logits_per_image.softmax(dim=1).mean(dim=0)
                    best=int(scores.argmax()); score=float(scores[:len(topics)].sum()); decision='WATCH' if best<len(topics) else 'SKIP'
                self.results.put((token,labels[best],score,decision,None))
            except Exception as e:self.results.put((token,'',0,'',str(e)))
        threading.Thread(target=work,daemon=True).start()
    def poll(self):
        while not self.results.empty():
            token,topic,score,decision,error=self.results.get()
            if token!=self.token or not self.running:continue
            self.pending=False
            if error:self.stop(); self.status.set('AI error: '+error); continue
            self.db.execute('INSERT INTO history(video,topic,score,decision) VALUES(?,?,?,?)',(self.files[self.index].name,topic,score,decision)); self.db.commit()
            self.status.set(f'{decision} | {topic} | relative interest score: {score:.0%} | Play {self.plan.play}/{self.plan.repeats} | Round {self.plan.round}/{self.plan.rounds}')
            if decision=='WATCH':self.cached=(topic,score)
            if decision=='SKIP':self.root.after(1000,lambda t=token:self.next() if self.running and t==self.token else None)
            else:self.tick(token)
        self.root.after(100,self.poll)
    def history(self):
        w=tk.Toplevel(self.root); w.title('Decision history'); t=tk.Text(w,width=100,height=25); t.pack()
        for row in self.db.execute('SELECT timestamp,video,topic,score,decision FROM history ORDER BY rowid DESC LIMIT 200'):t.insert('end',f'{row[0]} | {row[1]} | {row[2]} | {row[3]:.0%} | {row[4]}\n')
        t.configure(state='disabled')
    def close(self):self.stop(); self.db.close(); self.root.destroy()

if __name__=='__main__':
    root=tk.Tk(); Agent(root); root.mainloop()
