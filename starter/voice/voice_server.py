"""Local voice server: speech-to-text + text-to-speech, reachable ONLY from this computer.

    pip install -r requirements.txt
    python voice_server.py            # http://127.0.0.1:8790

    GET  /health                      -> {"ok": true, "build": "..."}
    POST /stt     (body: WAV bytes)   -> {"text": "..."}
    POST /speak   (JSON {"text": ..., "voice": optional}) -> MP3 bytes

Speech-to-text runs on your CPU with faster-whisper, so audio never leaves the laptop.
Text-to-speech uses edge-tts (needs internet); an offline fallback is noted below.
Build any front end on top: a push-to-talk hotkey, a floating face, a web page.
"""
from __future__ import annotations

import asyncio
import io
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BUILD = "byoj-voice-1"
HOST, PORT = "127.0.0.1", int(os.environ.get("VOICE_PORT", "8790"))  # never 0.0.0.0
MAX_AUDIO = 25 * 1024 * 1024
VOICE = os.environ.get("VOICE_NAME", "en-US-AndrewMultilingualNeural")
WHISPER_SIZE = os.environ.get("WHISPER_SIZE", "base")  # tiny | base | small | medium

_model = None


def stt(wav: bytes) -> str:
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(WHISPER_SIZE, device="cpu", compute_type="int8")
    segments, _ = _model.transcribe(io.BytesIO(wav), vad_filter=True, beam_size=1)
    return " ".join(s.text.strip() for s in segments).strip()


async def _tts(text: str, voice: str) -> bytes:
    import edge_tts
    out = bytearray()
    async for chunk in edge_tts.Communicate(text, voice).stream():
        if chunk["type"] == "audio":
            out += chunk["data"]
    return bytes(out)


def tts(text: str, voice: str = VOICE) -> bytes:
    # Offline fallback idea: Piper (https://github.com/rhasspy/piper) or the OS voice.
    return asyncio.run(_tts(text[:3000], voice))


class Handler(BaseHTTPRequestHandler):
    server_version = "jarvis-voice"

    def _send(self, code: int, body: bytes, ctype: str = "application/json") -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj: dict) -> None:
        self._send(code, json.dumps(obj).encode())

    def _local_only(self) -> bool:
        # Defence in depth: refuse browsers on other sites (DNS-rebinding / CSRF style tricks).
        host = (self.headers.get("Host") or "").split(":")[0]
        origin = self.headers.get("Origin")
        if host not in ("127.0.0.1", "localhost") or (origin and not origin.startswith(("http://127.0.0.1", "http://localhost"))):
            self._json(403, {"error": "local only"})
            return False
        return True

    def do_GET(self) -> None:
        if not self._local_only():
            return
        if self.path == "/health":
            return self._json(200, {"ok": True, "build": BUILD})
        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if not self._local_only():
            return
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_AUDIO:
            return self._json(413, {"error": "empty or too large"})
        body = self.rfile.read(n)
        try:
            if self.path == "/stt":
                return self._json(200, {"text": stt(body)})
            if self.path == "/speak":
                req = json.loads(body)
                text = str(req.get("text", "")).strip()
                if not text:
                    return self._json(400, {"error": "no text"})
                return self._send(200, tts(text, str(req.get("voice") or VOICE)), "audio/mpeg")
        except Exception as e:
            return self._json(500, {"error": type(e).__name__})
        self._json(404, {"error": "not found"})

    def log_message(self, fmt: str, *args) -> None:  # don't log request bodies or text
        print(f"{self.command} {self.path} -> {args[1] if len(args) > 1 else ''}")


if __name__ == "__main__":
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Voice server {BUILD} on http://{HOST}:{PORT}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
