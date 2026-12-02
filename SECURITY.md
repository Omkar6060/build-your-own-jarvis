# Security

## This repo contains no secrets

Everything private (tokens, API keys, chat IDs, server addresses) goes in **your own `.env`**, which git ignores. If you fork this repo:

- Never commit `.env`, keys, logs, meeting notes or the `data/` folder.
- Turn on GitHub **secret scanning** and **push protection**: *Settings → Code security*.
- This repo runs [gitleaks](https://github.com/gitleaks/gitleaks) on every push and pull request (`.github/workflows/secret-scan.yml`). Run it locally too, with pre-commit:

```bash
pip install pre-commit && pre-commit install   # scans every commit before it's made
```

## If you leaked a key

1. **Revoke or rotate it at the provider immediately.** That's the only real fix; bots scrape GitHub within minutes.
2. Then remove it from git history (`git filter-repo`) and force-push.
3. Check the provider's usage and billing for activity that isn't yours.

## Reporting a problem in this repo

Found a security issue in the starter code? Please **don't open a public issue**. Use GitHub's *Report a vulnerability* button (Security tab → Advisories), and I'll reply as soon as I can.

## Scope reminder

The starter kit is a learning project. Review it before you run it, especially anything with `sudo`, and use it on servers and accounts you own.
