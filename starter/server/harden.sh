#!/usr/bin/env bash
# Harden a fresh Ubuntu/Debian or Oracle Linux/RHEL-family server for your assistant.
# Usage:  sudo bash harden.sh          (read it first. Always read scripts before running them with sudo)
#
# What it does (and nothing else):
#   1. updates packages + turns on automatic security updates
#   2. SSH: key-only login, no root login  (ONLY if your user already has an SSH key)
#   3. firewall: allow SSH, deny other incoming
#   4. fail2ban against SSH brute force
#   5. creates ~/jarvis with private permissions
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Run with sudo: sudo bash $0"; exit 1; }
USER_NAME="${SUDO_USER:-}"
[ -n "$USER_NAME" ] && [ "$USER_NAME" != "root" ] || { echo "Run as your normal user with sudo, not as root."; exit 1; }
USER_HOME="$(getent passwd "$USER_NAME" | cut -d: -f6)"
log() { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }

if command -v apt-get >/dev/null; then PM=apt; elif command -v dnf >/dev/null; then PM=dnf; else echo "Unsupported OS"; exit 1; fi

log "1/5 Updating packages and enabling automatic security updates"
if [ "$PM" = apt ]; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq && apt-get -y -qq upgrade
  apt-get -y -qq install unattended-upgrades fail2ban ufw iptables
  dpkg-reconfigure -f noninteractive unattended-upgrades
else
  dnf -y -q upgrade
  dnf -y -q install oracle-epel-release-el"$(rpm -E %rhel)" 2>/dev/null || dnf -y -q install epel-release || true
  dnf -y -q install dnf-automatic fail2ban firewalld
  sed -i 's/^apply_updates.*/apply_updates = yes/; s/^upgrade_type.*/upgrade_type = security/' /etc/dnf/automatic.conf
  systemctl enable --now dnf-automatic.timer
fi

log "2/5 SSH: key-only login"
AUTH_KEYS="$USER_HOME/.ssh/authorized_keys"
if [ -s "$AUTH_KEYS" ]; then
  mkdir -p /etc/ssh/sshd_config.d   # "00-" so it wins: sshd keeps the FIRST value it reads (cloud images ship 50-cloud-init.conf)
  cat > /etc/ssh/sshd_config.d/00-jarvis-hardening.conf <<'EOF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
MaxAuthTries 3
X11Forwarding no
EOF
  if grep -qE '^\s*Include\s+/etc/ssh/sshd_config.d' /etc/ssh/sshd_config; then
    sshd -t && (systemctl reload ssh 2>/dev/null || systemctl reload sshd)
    echo "Key-only SSH is on. KEEP THIS SESSION OPEN and test a new login in another terminal."
  else
    echo "Your sshd_config has no Include line; add the settings in 00-jarvis-hardening.conf by hand."
  fi
else
  echo "SKIPPED: $AUTH_KEYS is empty. Add your SSH public key first, or you could lock yourself out."
fi

log "3/5 Firewall: allow SSH only"
ON_OCI=no; grep -qi oraclecloud /sys/class/dmi/id/chassis_asset_tag 2>/dev/null && ON_OCI=yes
if [ "$PM" = apt ] && [ "$ON_OCI" = yes ]; then
  # Oracle warns that ufw can break OCI Ubuntu images (it rewrites their iptables rules).
  echo "Oracle Cloud detected: keeping Oracle's built-in iptables rules (SSH only) instead of ufw."
  echo "Keep the cloud Security List limited to port 22. Check rules: sudo iptables -L INPUT -n"
elif [ "$PM" = apt ]; then
  ufw default deny incoming >/dev/null; ufw default allow outgoing >/dev/null
  ufw allow OpenSSH >/dev/null; ufw --force enable >/dev/null; ufw status verbose | head -n 12
else
  systemctl enable --now firewalld
  firewall-cmd --permanent --add-service=ssh >/dev/null; firewall-cmd --reload >/dev/null
  firewall-cmd --list-services
fi

log "4/5 fail2ban for SSH"
cat > /etc/fail2ban/jail.d/jarvis-sshd.local <<'EOF'
[sshd]
enabled = true
maxretry = 5
findtime = 10m
bantime = 1h
EOF
[ "$PM" = dnf ] && printf 'backend = systemd\n' >> /etc/fail2ban/jail.d/jarvis-sshd.local
systemctl enable --now fail2ban; systemctl restart fail2ban
sleep 2; fail2ban-client status sshd | head -n 5 || true

log "5/5 Private working folder"
install -d -m 700 -o "$USER_NAME" -g "$(id -gn "$USER_NAME")" "$USER_HOME/jarvis"
echo "Created $USER_HOME/jarvis (only you can read it)."

log "Done. Listening ports right now:"
ss -tlnp | awk 'NR==1 || /LISTEN/'
echo
echo "Next: install Tailscale (https://tailscale.com/download) so your laptop reaches this server privately."
