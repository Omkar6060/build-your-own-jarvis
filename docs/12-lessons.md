# 12 · Lessons and real bugs

Things that cost me hours. Each one has the symptom, the cause, and the fix.

### 1. "Voice is broken: 503"
- **Symptom:** the voice app suddenly returned `503` for every request.
- **Cause:** an **old copy** of the app was still set to start with Windows. It grabbed the same port first, so the new app was talking to the old server.
- **Fix:** remove the old autostart, kill processes by command line, rename old files to `.old` (don't delete them yet), and have the app check `/health` returns its own build number.
- **Lesson:** when "nothing changed" but it broke, check **what's actually listening on the port**.

### 2. The limit that kept resetting itself
- **Symptom:** I set a tool's daily AI-usage cap to 25%, and later it was back at 80%.
- **Cause:** the tool's own setup/training command **rewrote its config file** with defaults.
- **Fix:** a tiny `enforce-cap.sh` that re-applies my value, called by a wrapper after every command.
- **Lesson:** never assume a config stays put. Re-assert critical settings and alert if they drift.

### 3. A build script that tried to delete its own folder
- **Symptom:** a static-site build failed inside Docker with a "device or resource busy" error on `rmtree`.
- **Cause:** the output folder was a **mounted volume**. You can empty a mount point, but you can't delete it.
- **Fix:** empty the folder's contents, then `os.makedirs(path, exist_ok=True)`.

### 4. New feature wiped old data
- **Symptom:** after adding "leads" to an admin JSON file, the dashboard lost its seeded data.
- **Cause:** the first lead created the file with **only** a `leads` key, and the app treated "file exists" as "already seeded".
- **Fix:** merge defaults when keys are missing, instead of checking whether the file exists.
- **Lesson:** writes from two features to one file need a merge, and a lock.

### 5. Two programs, one Telegram bot
- **Symptom:** a setup script couldn't list the bot's chats; the agent's messages went missing.
- **Cause:** only one program can long-poll a bot token at a time (`409 Conflict`).
- **Fix:** separate bots for separate programs, or route everything through one.

### 6. Fonts and CDNs in locked-down environments
- **Symptom:** pages looked broken in a sandbox and in some previews.
- **Cause:** external font/CDN hosts were blocked.
- **Fix:** self-host fonts and scripts, and always set system-font fallbacks.

## Bigger lessons

- **Logs are your second brain.** Every agent logs what it did and why, in plain text.
- **"Dry run" every agent.** `--dry-run` prints what it *would* send.
- **Small wins compound.** My system is many 50–200-line pieces, not one giant program.
- **Build in public, safely.** Share the architecture and the lessons. Keep your server, keys and data private.

---

Built something with this? Open an issue to show it off, or tag me on Instagram/LinkedIn. 🙌
