# 08 · Meeting copilot

A side panel that listens to a call, writes running notes, gives a quick review every few minutes, and turns action items into reminders.

> ⚖️ **Consent first.** Tell everyone on the call you're taking AI notes. Recording people without consent is illegal in many places and rude everywhere. Make "I'm taking AI notes, OK?" your opening line.

## How mine works

```mermaid
flowchart LR
  mic[Your mic] --> mix
  sys[Laptop sound<br/>= the other side] --> mix[Chunker<br/>8–25 s at quiet gaps]
  mix --> stt[Speech → text]
  stt --> dedupe[Remove echo duplicates]
  dedupe --> notes[Running transcript]
  notes -- every 2 min --> review[LLM: summary + suggestions]
  notes -- at the end --> final[LLM: decisions, action items, owners, dates]
  final --> file[(notes .md file)]
  final --> remind[Reminders → Telegram]
```

## Building blocks

- **Capture both sides:** your mic, plus "loopback" (what your speakers play). On Windows, the `PyAudioWPatch` package can record WASAPI loopback. On macOS you need a virtual audio device such as BlackHole.
- **Chunk at silences**, not fixed lengths, so you don't cut words in half.
- **Dedupe:** your mic also hears your speakers, so drop near-duplicate lines (Python's `difflib` ratio > 0.85 works).
- **Two prompts:** a short live "what's happening / what to ask next" prompt, and a careful final "decisions, action items (owner + date), open questions" prompt.
- **Save locally first** (a Markdown file per meeting), then optionally hand action items to the brain to create reminders. Creating reminders for yourself is safe; emailing attendees is risky, so it goes through the gate.

## Privacy

- Transcribe locally if you can. Send the LLM text only.
- Don't keep the raw audio unless you need it.
- Keep meeting notes out of public repos (`.gitignore` already blocks `meetings/`).

Next: [09 – Website leads](09-website-leads.md)
