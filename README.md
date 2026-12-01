# Video Watcher

A Python desktop prototype that uses CLIP to classify local videos and decide whether to watch or skip them.

## Installation and usage

VIDEO WATCHER
Use Python 3.11 or 3.12 with Tkinter (included in standard Windows/macOS Python installers; Linux may need python3-tk).
Open a terminal in this folder:
  python -m venv .venv
Windows: .venv\Scripts\python -m pip install -r requirements.txt
Windows: .venv\Scripts\python main.py
macOS/Linux: .venv/bin/python -m pip install -r requirements.txt
macOS/Linux: .venv/bin/python main.py
Choose a folder of your own MP4 videos, enter interests, press Start.
First analysis requires internet to download CLIP weights. CPU supported.
This is a silent local video player. It samples the first three seconds of each clip, classifies frames against your topics, and either finishes the clip or advances. Scores are relative to candidate labels, not calibrated probabilities. History is stored in memory.db; it does not retrain the model. No audio analysis, social media automation, or paid API. Stop cancels playback; a running model download/inference may finish in the background. Full GUI and model execution have not been tested in this environment.

## Windows quick start

Run `setup.bat` once, then `run.bat`.

## Limitations

Local videos only; no social media integration. Full GUI and inference are not yet runtime-tested.

## V2 playback settings
Before Start, choose plays per video (1–10000), feed rounds (1–10000), speed (0.5–2x), AI decision or Watch all, and optional shuffle. Counts are total plays, not extra replays. Settings apply at Start. AI mode repeats only accepted videos; skipped videos advance immediately. Watch all bypasses the AI model. Next skips remaining repeats for the current video. Stop cancels the session; Start begins a new session. Shuffle happens once at session start. Playback is silent and local only. History records AI decisions, not individual replays. Unreadable files are skipped; if no readable files remain in the current round, playback stops.

Run playback counter tests with `python -m unittest test_playback`.
