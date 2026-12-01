from flask import Flask, render_template_string
import os
app = Flask(__name__)
PAGE = r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Video Watcher</title><style>body{background:#101827;color:#e5edf7;font:16px system-ui;margin:0}main{max-width:850px;margin:40px auto;padding:20px}section{background:#1e293b;padding:20px;border-radius:14px;margin:16px 0}label{display:block;margin:12px 0}input,select,button{font:inherit;padding:9px;border-radius:7px;border:1px solid #64748b}button{background:#2563eb;color:white;cursor:pointer;margin:5px}video{width:100%;max-height:480px;background:black}small{color:#b8c6d9} .settings{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}textarea{box-sizing:border-box;width:100%;min-height:100px;font:inherit;padding:10px}iframe{width:100%;height:480px;border:0;background:black} [hidden]{display:none!important}</style><main><h1>Video Watcher V4.1</h1><small>Local video playback • Your files stay in your browser</small><section><h2>YouTube &amp; TikTok links</h2><label>Paste one public video link per line<textarea id="links" placeholder="https://www.youtube.com/watch?v=...&#10;https://www.tiktok.com/@user/video/..."></textarea></label><button id="queue">Load links</button><button id="prevLink">Previous</button><button id="nextLink">Next link</button><button id="closeLink">Close player</button><p id="linkStatus" role="status"></p><iframe id="embed" title="External video player" allow="encrypted-media; fullscreen; picture-in-picture" allowfullscreen hidden referrerpolicy="strict-origin-when-cross-origin"></iframe><p><a id="original" target="_blank" rel="noopener noreferrer" hidden style="color:#93c5fd">Open original video</a></p><small>External videos use official embedded players and manual playback. Private, restricted or non-embeddable videos may not play. Use full TikTok video links, not shortened links.</small></section><section><h2>Local videos</h2><label>Select your videos <input id="files" type="file" accept="video/*" multiple></label><div class="settings"><label>Plays per video <input id="repeat" type="number" min="1" max="10000" value="5"></label><label>Feed rounds <input id="rounds" type="number" min="1" max="10000" value="1"></label><label>Speed <select id="speed"><option>0.5</option><option selected>1</option><option>1.5</option><option>2</option></select></label><label><input id="shuffle" type="checkbox"> Shuffle</label></div></section><section><video id="player" controls playsinline></video><div><button id="start">Start</button><button id="stop">Stop</button><button id="next">Next video</button></div><p id="status" role="status">Select videos to begin.</p><p id="count">Completed plays: 0</p></section><small>Keep this tab open. This version does not automate external websites or include AI recognition.</small></main><script>
const $=id=>document.getElementById(id), v=$('player');
let files=[],index=0,play=1,round=1,completed=0,repeat=1,rounds=1,speed=1,running=false,url=null;
function stop(message='Stopped'){running=false;v.pause();v.removeAttribute('src');v.load();if(url){URL.revokeObjectURL(url);url=null;} $('status').textContent=message;}
function load(){if(!running)return;v.pause();if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(files[index]);v.src=url;v.playbackRate=speed;$('status').textContent=`${files[index].name} | Video ${index+1}/${files.length} | Play ${play}/${repeat} | Round ${round}/${rounds}`;v.play().catch(()=>{if(running)$('status').textContent+=' — press Play if playback is blocked.';});}
function advance(){play=1;index++;if(index>=files.length){index=0;round++;}if(round>rounds){stop('Session complete');return;}load();}
$('start').onclick=()=>{stop();files=Array.from($('files').files);if(!files.length){$('status').textContent='Choose at least one video.';return;}if(!$('repeat').checkValidity()||!$('rounds').checkValidity()){ $('status').textContent='Enter counts between 1 and 10000.';return;}repeat=Number($('repeat').value);rounds=Number($('rounds').value);if(!Number.isInteger(repeat)||!Number.isInteger(rounds)||repeat<1||rounds<1){$('status').textContent='Enter positive whole numbers.';return;}speed=Number($('speed').value);if($('shuffle').checked){for(let i=files.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[files[i],files[j]]=[files[j],files[i]];}}index=0;play=1;round=1;completed=0;$('count').textContent='Completed plays: 0';running=true;load();};
$('stop').onclick=()=>stop();$('next').onclick=()=>{if(running)advance();};v.onended=()=>{if(!running)return;completed++;$('count').textContent='Completed plays: '+completed;if(play<repeat){play++;load();}else advance();};v.onerror=()=>{if(running)stop('Cannot play this file. Try a browser-supported MP4 or WebM.');};

const embed=$('embed'), original=$('original');
let links=[], linkIndex=0;
function parseLink(raw){
  let u; try{u=new URL(raw.trim());}catch{return null;}
  if(u.protocol!=='https:' || u.username || u.password || u.port)return null;
  const host=u.hostname.toLowerCase(), parts=u.pathname.split('/').filter(Boolean);
  let id=null;
  if(host==='youtu.be')id=parts[0];
  else if(['youtube.com','www.youtube.com','m.youtube.com'].includes(host)){
    if(parts[0]==='watch')id=u.searchParams.get('v');
    else if(['shorts','live','embed'].includes(parts[0]))id=parts[1];
  }
  if(id && /^[A-Za-z0-9_-]{11}$/.test(id))return {src:'https://www.youtube-nocookie.com/embed/'+id+'?autoplay=0',original:'https://www.youtube.com/watch?v='+id,type:'YouTube'};
  if(['tiktok.com','www.tiktok.com','m.tiktok.com'].includes(host) && parts.length===3 && /^@[A-Za-z0-9_.]+$/.test(parts[0]) && parts[1]==='video' && /^[0-9]{10,25}$/.test(parts[2]))return {src:'https://www.tiktok.com/player/v1/'+parts[2]+'?autoplay=0&loop=0',original:'https://www.tiktok.com/'+parts.join('/'),type:'TikTok'};
  return null;
}
function closeLink(){embed.removeAttribute('src');embed.hidden=true;original.hidden=true;$('linkStatus').textContent='Player closed.';}
function showLink(){if(!links.length){$('linkStatus').textContent='Load video links first.';return;}stop('Local playback stopped.');const item=links[linkIndex];embed.src=item.src;embed.hidden=false;original.href=item.original;original.hidden=false;$('linkStatus').textContent=item.type+' | Link '+(linkIndex+1)+' / '+links.length+' — press play in the player.';}
$('queue').onclick=()=>{const lines=$('links').value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean);const parsed=lines.map(parseLink);if(!lines.length||parsed.some(x=>!x)){ $('linkStatus').textContent='Enter valid full HTTPS YouTube or TikTok video links, one per line.';return;}links=parsed;linkIndex=0;showLink();};
$('prevLink').onclick=()=>{if(linkIndex>0){linkIndex--;showLink();}else{$('linkStatus').textContent='No previous link.';}};
$('nextLink').onclick=()=>{if(linkIndex+1<links.length){linkIndex++;showLink();}else{$('linkStatus').textContent='No next link. Add more links and load them.';}};
$('closeLink').onclick=closeLink;
$('start').addEventListener('click',closeLink,true);
</script></html>'''
@app.get('/')
def home():
    return render_template_string(PAGE)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
