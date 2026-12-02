# 09 · Website leads → your phone

Problem I had: people contacted my startup's website, but only one person's number was on it, so I couldn't see who was reaching out. Fix: every form submission lands in a private inbox **and** pings Telegram within seconds.

```mermaid
flowchart LR
  form[Contact / apply form] -->|POST JSON| ep[Lead endpoint]
  ep --> checks{Origin OK?<br/>Honeypot empty?<br/>Rate limit OK?}
  checks -- no --> drop[Quietly drop]
  checks -- yes --> store[(Private leads file<br/>outside web root)]
  store --> reply[Reply 'thanks' to visitor]
  reply --> alert[Telegram + email alert]
  store --> inbox[Admin inbox page<br/>login required]
```

## The checklist that makes it safe

- **Store leads outside the public web folder**, with `0600` permissions. Leads are personal data.
- **Check `Origin`** so other sites can't post to your endpoint.
- **Honeypot field:** a hidden input humans never fill. If it's filled, it's a bot, so pretend success and drop it.
- **Rate limit per visitor** (hash the IP, don't store it raw) and a daily cap site-wide.
- **Sanitise and cap lengths** on every field, and strip control characters.
- **Reply to the visitor first, then send alerts**, so a slow Telegram call never makes your form feel broken.
- **Bot token and alert settings live in a private config file** on the server, never in the endpoint's code.
- The admin inbox sits **behind a login**, and the page is `noindex`.
- Update your **privacy policy** to say you store enquiries and why.

## Bonus: count button taps, not people

Want to know if people tap "WhatsApp us"? Count taps per day anonymously (`navigator.sendBeacon`). Counts with no personal data still tell you what works.

The same pattern works in PHP (shared hosting), Python (Flask/FastAPI) or a serverless function.

Next: [10 – Dashboard](10-dashboard.md)
