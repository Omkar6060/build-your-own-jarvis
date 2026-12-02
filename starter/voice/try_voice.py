"""Quick test for the voice server: speaks a sentence and saves it as hello.mp3.

    python try_voice.py "Hello, I am your assistant."
"""
import json
import sys
import urllib.request

text = " ".join(sys.argv[1:]) or "Hello. Voice server is working."
req = urllib.request.Request("http://127.0.0.1:8790/speak", data=json.dumps({"text": text}).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=60) as r, open("hello.mp3", "wb") as f:
    f.write(r.read())
print("Saved hello.mp3. Play it to hear your assistant.")
