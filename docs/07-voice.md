# 07 · Voice assistant ("talks back, like JARVIS")

The voice part runs **on your laptop**, because that's where your mic and speakers are, and it keeps raw audio off the internet.

```mermaid
flowchart LR
  mic[🎙️ Mic] --> stt["Speech → text<br/>faster-whisper (local)"]
  stt --> brain{{Brain on server<br/>via private network}}
  brain --> tts["Text → speech<br/>edge-tts / local TTS"]
  tts --> spk[🔊 Speakers]
```

## The starter: a local voice server

[`voice_server.py`](../starter/voice/voice_server.py) is a tiny HTTP server **bound to 127.0.0.1** (only your own laptop can reach it) with two endpoints:

- `POST /stt`: send WAV audio, get text back (faster-whisper, on your CPU).
- `POST /speak`: send text, get MP3 back (edge-tts neural voices).

```bash
cd starter/voice
python -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python voice_server.py                         # http://127.0.0.1:8790
```

Then build any front end you like on top: a push-to-talk hotkey, a floating face in a window, a web page. Mine is a small always-on-top popup with an animated face.

## Choices and trade-offs

| Piece | Local option | Cloud option |
|---|---|---|
| Speech-to-text | faster-whisper `base`/`small` (private, free) | hosted Whisper/STT APIs (faster on weak laptops) |
| Text-to-speech | Piper / system voices (offline) | edge-tts (great voices, needs internet) |
| Wake word | openWakeWord / Porcupine | n/a |

Start with **push-to-talk**. A wake word that's always listening is harder and less private.

## Gotchas I hit

- **Two copies, one port.** An old copy of my voice app auto-started with Windows and grabbed the same port. The new app's requests went to the old server, which returned `503`. Fix: remove the old autostart, kill old processes, and make the app check `/health` returns *its own* build number.
- **Text-to-speech libraries break when the online service changes.** Pin the version, and keep an offline fallback voice so the assistant never goes mute.
- Echo: if it hears itself through the speakers, mute the mic while it's speaking.

Next: [08 – Meeting copilot](08-meeting-copilot.md)
