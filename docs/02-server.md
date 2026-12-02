# 02 · The server

Goal: a small always-on Linux machine you can only enter with your SSH key.

## 1. Get a VM

Any provider works. I use **Oracle Cloud Always Free** (an Ampere ARM VM). Check the provider's current free limits before you sign up. Pick **Ubuntu 22.04/24.04** or **Oracle Linux**. Both work with this guide.

When creating it:

- **Upload your SSH public key.** Never use password login.
- In the cloud firewall (security list / security group), allow **only port 22** to start. Open nothing else until you need it.

Make a key on your laptop if you don't have one:

```bash
ssh-keygen -t ed25519 -C "my-jarvis"
# public key:  ~/.ssh/id_ed25519.pub   → paste into the cloud console
# private key: ~/.ssh/id_ed25519       → never share, never commit
```

## 2. First login and hardening

```bash
ssh <user>@<your-server-ip>
git clone https://github.com/Omkar6060/build-your-own-jarvis.git
sudo bash build-your-own-jarvis/starter/server/harden.sh
```

[`harden.sh`](../starter/server/harden.sh) does the boring, important things:

- Updates packages and turns on automatic security updates
- Turns off SSH password login and root login (**only after it checks you have a key**)
- Turns on a firewall allowing only SSH
- Installs `fail2ban` to block brute-force attempts
- Creates `~/jarvis` with private permissions

Read the script before you run it. That's a good habit for any script from the internet, including mine.

## 3. Private network (recommended)

Install [Tailscale](https://tailscale.com/download) on the server and your laptop. Your laptop then reaches the server on a private `100.x.y.z` address, so your voice app and dashboard never need a public port. You can even close port 22 to the public internet later and SSH only over Tailscale.

## 4. Keep secrets in one place

```bash
cp .env.example .env
chmod 600 .env        # only your user can read it
```

Never paste the contents of `.env` into a chat, an issue, a screenshot or an LLM prompt.

## 5. Check yourself

```bash
sudo ss -tlnp            # what's listening? Expect only :22 publicly
sudo ufw status || sudo firewall-cmd --list-all
sudo fail2ban-client status sshd
```

Next: [03 – The brain](03-brain.md)
