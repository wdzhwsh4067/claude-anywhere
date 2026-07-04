<div align="center">

# 🧳 claude-anywhere

**Claude Code in your pocket.**

Your Claude account lives on one stable server and never moves.
You reach it from any browser, on any device, anywhere — phone included.

[![CI](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml/badge.svg)](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Backend](https://img.shields.io/badge/backend-1_file,_~200_lines-orange.svg)](app.py)
[![No build](https://img.shields.io/badge/frontend-1_html_file,_zero_build-orange.svg)](index.html)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](../../pulls)

[English](README.md) · [简体中文](README.zh-CN.md)

<img src="docs/demo.gif" width="840" alt="claude-anywhere web console demo"/>

</div>

---

## Why this exists

Two problems, one fix.

**Problem 1 — account risk.** Anthropic's fraud detection hates accounts that "move around": new IPs every day, mismatched timezones, datacenter exit nodes shared by thousands of strangers. If your network situation forces you through proxies or changing networks, your account looks stolen — and accounts that look stolen get banned, even with zero content violations.

**Problem 2 — Claude Code is chained to your desk.** It's a terminal app. Laptop closed = session gone. No way to fire off a task from your phone on the way home and collect the result after dinner.

**The fix is embarrassingly simple:** stop moving the account, move yourself.

Install Claude Code on one small VPS. Log in **once**. Keep it alive 24/7 inside tmux. Then talk to it through a tiny password-gated web page. From Anthropic's side, your account is a model citizen: same machine, same IP, same timezone, forever. From your side, Claude Code is now a website — open it from any device, on any network, no VPN, no SSH app, no reconnect dance.

> Running this setup for 6 months: **0 bans, 0 warnings**, and a new habit of assigning tasks from bed and waking up to finished work. ☕

<div align="center">
<img src="docs/mobile.gif" width="300" alt="assign a task from your phone at night, wake up to it done"/>
<br><sub><i>Tap a task in before bed · Claude works on the server all night · wake up to it shipped</i></sub>
</div>

## How it works

No agents, no daemons on your devices, no database, no build step. The whole trick is ~200 lines of Python wrapping two tmux commands:

```
            you — phone / laptop / tablet, any network
                          │
                          │  HTTPS + access token
                          ▼
┌───────────────────── your server ─────────────────────────┐
│                                                           │
│   app.py (FastAPI)                                        │
│     GET  /api/screen ── tmux capture-pane ──► live view   │
│     POST /api/send   ── tmux send-keys   ──► your input   │
│                                                           │
│   tmux session "claude-web"                               │
│     └── while true; do claude; sleep 2; done              │
│         (Claude Code, alive 24/7, auto-respawn)           │
│                                                           │
└───────────────────────────────────────────────────────────┘
                          │
                          │  one machine · one IP · forever
                          ▼
                      Anthropic
        (sees a boringly consistent account 😇)
```

The browser polls the pane every 2 seconds and re-renders it as text. Your message is injected literally into Claude Code's own input box — you're not exposed to a raw shell.

## Features

- 🖥️ **Live terminal view** — exactly what you'd see over SSH, in a browser tab
- 📱 **Phone-first ergonomics** — big input box, tap buttons for `Enter` / `Esc (interrupt)` / arrows / `Ctrl-C` / option picks
- 🗂️ **Multi-window** — spin up parallel Claude Code instances as tabs, close them when done
- 🕘 **Full history browser** — reads Claude Code's own transcripts, so you can re-read entire past conversations (tmux scrollback can't show them; transcripts can)
- 🔐 **Token gate** — constant-time compared, stored in your browser after first login
- 🪶 **Absurdly small** — one Python file + one HTML file; if you don't like something, change it in minutes
- ♻️ **Self-healing** — the tmux loop respawns Claude if it ever exits; systemd units included for reboot-proofing

## Quickstart

On a server where [Claude Code](https://claude.com/claude-code) is installed and logged in:

```bash
git clone https://github.com/wdzhwsh4067/claude-anywhere.git
cd claude-anywhere
./setup.sh
```

That's it. The script checks deps, starts the 24/7 tmux session, generates an access token, prints it, and serves the console on `http://127.0.0.1:8091`.

<details>
<summary><b>Prefer to run things by hand?</b></summary>

```bash
# 1. deps
pip install fastapi uvicorn

# 2. a tmux session where Claude Code lives forever
tmux new-session -d -s claude-web "while true; do claude; sleep 2; done"

# 3. the console
export CLAUDE_WEB_TOKEN="pick-something-long-and-random"
python3 -m uvicorn app:app --host 127.0.0.1 --port 8091
```
</details>

### Configuration

| Env var | Default | What it does |
|---|---|---|
| `CLAUDE_WEB_TOKEN` | random per run | access token for the web UI |
| `CLAUDE_WEB_SESSION` | `claude-web` | tmux session name |
| `CLAUDE_WEB_WORKDIR` | `~` | directory Claude Code runs in (also where history is read from) |
| `CLAUDE_CMD` | `claude` | command that launches Claude Code |
| `HOST` / `PORT` | `127.0.0.1` / `8091` | bind address |

## Going 24/7 (production-ish)

1. **Survive reboots** — two systemd user units are included:
   ```bash
   cp deploy/*.service ~/.config/systemd/user/
   # edit claude-anywhere.service: set your token
   systemctl --user daemon-reload
   systemctl --user enable --now claude-web-tmux claude-anywhere
   loginctl enable-linger $USER
   ```
2. **Get HTTPS + a domain** — put the console behind any reverse proxy. The lazy-and-solid option: a [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/) or Caddy/nginx in front of `127.0.0.1:8091`. Add the site to your phone's home screen and it feels like an app.
3. **Optional second lock** — Cloudflare Access (free) in front of the domain, so even reaching the login page requires your email.

## Security notes, read them

This page is a **remote control for an AI agent that can run commands on your server**. Treat it accordingly:

- The app binds to `127.0.0.1` by default on purpose. Expose it only through a reverse proxy that terminates **HTTPS**.
- Use a long random `CLAUDE_WEB_TOKEN`. Don't post your domain publicly.
- The input box types into Claude Code's prompt, not a shell — but Claude itself can do whatever your Claude Code permission settings allow. Configure those consciously.
- One server, one account, few users. Don't share one console with a crowd.

## FAQ

**Why not just SSH from my phone?**
Try typing into a fullscreen TUI in a phone SSH client — dropped connections, tiny touch targets, no persistent view. This gives you a URL, a big textbox, and buttons for exactly the keys Claude Code needs. Also: your family/teammates can use it without knowing what SSH is.

**Why polling instead of a websocket terminal like ttyd/gotty?**
Full terminal emulators on a phone are the problem, not the solution. Polling `capture-pane` every 2s is dumb, robust, survives flaky mobile networks, and renders as selectable text. For an agent you *supervise* rather than *type at*, it's the right trade.

**Does Anthropic allow this?**
It's your account, on your server, running the official Claude Code CLI at its normal pace — one human driving one assistant. The point of this setup is to make your usage *more* boring and consistent, not to multiplex, resell, or automate abuse. Anthropic's terms still apply to what you do with it; check that your use of Claude complies with their policies in your situation.

**Claude Code shows a trust prompt in new windows.**
First boot of a fresh window asks "do you trust this folder" — tap `1` in the quick keys. That's what those `1`/`2` buttons are for.

**Can I run it somewhere other than my home directory?**
Set `CLAUDE_WEB_WORKDIR=/path/to/project` — new windows start there and the history browser reads that project's transcripts.

## Contributing

It's ~200 lines of Python and ~200 of HTML/JS — read it in one sitting, then PR away. Ideas that would be great:

- [ ] xterm.js render mode (keep polling as fallback)
- [ ] Push notification when Claude finishes / asks a question
- [ ] Multiple tmux sessions (one per project) in the UI
- [ ] Basic mobile PWA manifest

## Star history

[![Star History Chart](https://api.star-history.com/svg?repos=wdzhwsh4067/claude-anywhere&type=Date)](https://star-history.com/#wdzhwsh4067/claude-anywhere&Date)

## License

[MIT](LICENSE). Do whatever, just don't blame us.

---

<div align="center">

**If this saved your account (or your commute), a ⭐ says thanks.**

</div>
