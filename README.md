<div align="center">

# 🧳 claude-anywhere

### Claude Code in your pocket.

**Park your Claude account on one stable server so it never gets banned — then drive it from any browser, on any device, including your phone.**

[![CI](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml/badge.svg)](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Backend](https://img.shields.io/badge/backend-1_file_·_~200_lines-orange.svg)](app.py)
[![No build](https://img.shields.io/badge/frontend-1_html_·_zero_build-orange.svg)](index.html)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](../../pulls)

**English** · [简体中文](README.zh-CN.md)

<img src="docs/demo.gif" width="840" alt="claude-anywhere web console demo"/>

</div>

> [!NOTE]
> Not a fork, not a wrapper API, not a reseller. Just the **official Claude Code CLI** running where it's happy, plus ~200 lines of Python so you can reach it from a phone. Your account, your server, your keys.

## Contents

- [The problem](#the-problem)
- [The fix](#the-fix)
- [Quickstart](#quickstart)
- [How it works](#how-it-works)
- [Features](#features)
- [How it compares](#how-it-compares)
- [Who this is for](#who-this-is-for)
- [Configuration](#configuration)
- [Run it 24/7](#run-it-247)
- [Security](#security)
- [FAQ](#faq)
- [Roadmap](#roadmap)

## The problem

If you use Claude Code from a place it isn't officially available, you already know the two pains:

> [!WARNING]
> **Your account keeps getting banned.** Anthropic's fraud detection flags accounts that *move around* — a new IP every day, a timezone that doesn't match the IP, datacenter exit nodes shared by thousands of strangers. Get routed through proxies or hopping networks and your account looks stolen. Accounts that look stolen get banned — even with zero policy violations.

> [!NOTE]
> **Claude Code is chained to your desk.** It's a terminal app. Close the laptop and the session is gone. There's no way to fire off a task from your phone on the commute home and pick up the result after dinner.

## The fix

**Stop moving the account. Move yourself.**

Install Claude Code on one small VPS. Log in **once**. Keep it alive 24/7 in `tmux`. Then talk to it through a tiny, password-gated web page.

- **To Anthropic**, your account becomes a model citizen: same machine, same IP, same timezone — forever. Nothing to flag.
- **To you**, Claude Code is now just a website: open it from any device, on any network. No VPN, no SSH client, no reconnect dance.

> [!TIP]
> Six months on this setup: **0 bans, 0 warnings** — plus the unreasonably nice habit of assigning a task from bed and waking up to finished work. ☕

<div align="center">
<img src="docs/mobile.gif" width="300" alt="assign a task from your phone at night, wake up to it done"/>
<br><sub><i>Tap a task in before bed · Claude works on the server all night · wake up to it shipped</i></sub>
</div>

## Quickstart

On a server where [Claude Code](https://claude.com/claude-code) is already installed and logged in:

```bash
git clone https://github.com/wdzhwsh4067/claude-anywhere.git
cd claude-anywhere
./setup.sh
```

That's the whole thing. `setup.sh` checks dependencies, starts the 24/7 `tmux` session, generates an access token, prints it, and serves the console at `http://127.0.0.1:8091`. Point a browser at it, paste the token, done.

<details>
<summary><b>Prefer to wire it up by hand?</b></summary>

```bash
# 1. dependencies
pip install fastapi uvicorn

# 2. a tmux session where Claude Code lives forever
tmux new-session -d -s claude-web "while true; do claude; sleep 2; done"

# 3. the console
export CLAUDE_WEB_TOKEN="pick-something-long-and-random"
python3 -m uvicorn app:app --host 127.0.0.1 --port 8091
```
</details>

## How it works

No agents. No daemons on your devices. No database. No build step. The entire trick is ~200 lines of Python wrapping two `tmux` commands:

```
            you — phone / laptop / tablet, any network
                          │
                          │  HTTPS + access token
                          ▼
┌───────────────────── your server ─────────────────────────┐
│                                                            │
│   app.py (FastAPI)                                         │
│     GET  /api/screen ── tmux capture-pane ──► live view    │
│     POST /api/send   ── tmux send-keys   ──► your input    │
│                                                            │
│   tmux session "claude-web"                                │
│     └── while true; do claude; sleep 2; done               │
│         (Claude Code, alive 24/7, auto-respawn)            │
│                                                            │
└────────────────────────────────────────────────────────────┘
                          │
                          │  one machine · one IP · forever
                          ▼
                      Anthropic
        (sees a boringly consistent account 😇)
```

The browser polls the pane every 2 seconds and re-renders it as text. Your message is injected literally into Claude Code's own input box — you never touch a raw shell.

## Features

- 🖥️ **Live terminal view** — exactly what you'd see over SSH, in a browser tab.
- 📱 **Phone-first ergonomics** — big input box; tap buttons for `Enter` / `Esc (interrupt)` / arrows / `Ctrl-C` / option picks. Installable as a PWA — add to home screen and it behaves like a native app.
- 🗂️ **Multi-window** — spin up parallel Claude Code sessions as tabs, close them when done.
- 🕘 **Full history browser** — reads Claude Code's own transcripts, so you can re-read entire past conversations (the fullscreen TUI's scrollback can't show them; transcripts can).
- 🔐 **Token gate** — constant-time comparison, stored in your browser after first login.
- 🪶 **Absurdly small** — one Python file, one HTML file. Don't like something? Change it in minutes.
- ♻️ **Self-healing** — the `tmux` loop respawns Claude if it ever exits; systemd units included for reboot-proofing.

## How it compares

|                                | 🧳 **claude-anywhere** | API reseller / "中转" | Proxy & env juggling | Phone SSH app |
|--------------------------------|:----------------------:|:---------------------:|:--------------------:|:-------------:|
| Account stays unbanned         |  ✅ one stable IP      |  ⚠️ their risk, not yours |  ❌ endless cat-and-mouse |  ✅ |
| Your conversations stay private|  ✅ never leave your box |  ❌ routed through a middleman |  ✅ |  ✅ |
| Real Claude Code (agentic)     |  ✅ official CLI       |  ⚠️ depends on relay   |  ✅                  |  ✅ |
| Usable from a phone            |  ✅ built for it       |  ✅                    |  ➖ browser only     |  ❌ painful TUI |
| Ongoing cost                   |  VPS only (~$3–5/mo)   |  markup on every token |  VPS + paid proxy    |  VPS only |
| You fully own it               |  ✅                    |  ❌ rug-pull risk      |  ✅                  |  ✅ |

## Who this is for

- 🧑‍💻 **You use Claude Code and got banned** (or you're dreading it) and want the churn to just stop.
- 📱 **You want Claude on your phone** — assign work on the move, check it from the couch.
- 👨‍👩‍👧 **You want to share access with non-technical people** — family or teammates who should never have to learn SSH.
- 🧰 **You like owning your tools** — no middleman, no subscription-on-top, one file you can read in a sitting.

## Configuration

Everything is environment variables — nothing to edit in code.

| Env var | Default | What it does |
|---|---|---|
| `CLAUDE_WEB_TOKEN` | random per run | access token for the web UI |
| `CLAUDE_WEB_SESSION` | `claude-web` | tmux session name |
| `CLAUDE_WEB_WORKDIR` | `~` | directory Claude Code runs in (also where history is read from) |
| `CLAUDE_CMD` | `claude` | command that launches Claude Code |
| `HOST` / `PORT` | `127.0.0.1` / `8091` | bind address |

## Run it 24/7

1. **Survive reboots** — two systemd user units are included:
   ```bash
   cp deploy/*.service ~/.config/systemd/user/
   # edit claude-anywhere.service: set your token
   systemctl --user daemon-reload
   systemctl --user enable --now claude-web-tmux claude-anywhere
   loginctl enable-linger $USER
   ```
2. **Add HTTPS + a domain** — put the console behind any reverse proxy. Laziest solid option: a [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/), or Caddy / nginx in front of `127.0.0.1:8091`. Add the site to your phone's home screen and it feels like an app.
3. **Optional second lock** — [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/policies/access/) (free) in front of the domain, so even reaching the login page requires your email.

## Security

> [!IMPORTANT]
> This page is a **remote control for an AI agent that can run commands on your server.** Treat it with the respect that deserves.

- The app binds to `127.0.0.1` by default on purpose. Only expose it through a reverse proxy that terminates **HTTPS**.
- Use a long, random `CLAUDE_WEB_TOKEN`. Don't post your domain publicly.
- The input box types into Claude Code's prompt, not a shell — but Claude itself can do whatever your Claude Code permission settings allow. Configure those consciously.
- One server, one account, a few trusted users. Don't hand one console to a crowd.

## FAQ

<details>
<summary><b>Why not just SSH from my phone?</b></summary>

Try typing into a fullscreen TUI in a phone SSH client — dropped connections, tiny touch targets, no persistent view. This gives you a URL, a big textbox, and buttons for exactly the keys Claude Code needs. Bonus: family and teammates can use it without ever learning what SSH is.
</details>

<details>
<summary><b>Why polling instead of a websocket terminal like ttyd/gotty?</b></summary>

Full terminal emulators on a phone are the problem, not the solution. Polling `capture-pane` every 2s is dumb, robust, survives flaky mobile networks, and renders as selectable text. For an agent you *supervise* rather than *type at*, it's the right trade.
</details>

<details>
<summary><b>Does Anthropic allow this?</b></summary>

It's your account, on your server, running the official Claude Code CLI at its normal pace — one human driving one assistant. The point is to make your usage *more* boring and consistent, not to multiplex, resell, or automate abuse. Anthropic's terms still govern what you do with it; make sure your use of Claude complies with their policies in your situation.
</details>

<details>
<summary><b>Claude Code shows a "trust this folder" prompt in new windows.</b></summary>

First boot of a fresh window asks whether you trust the folder — tap `1` in the quick keys. That's exactly what those `1` / `2` buttons are for.
</details>

<details>
<summary><b>Can I run it somewhere other than my home directory?</b></summary>

Set `CLAUDE_WEB_WORKDIR=/path/to/project` — new windows start there, and the history browser reads that project's transcripts.
</details>

## Roadmap

- [x] Installable PWA (add-to-home-screen, app icon)
- [x] Full transcript history browser
- [x] Multi-window tabs
- [ ] Push notification when Claude finishes or asks a question
- [ ] xterm.js render mode (keep polling as fallback)
- [ ] Manage multiple tmux sessions (one per project) in the UI

Contributions welcome — it's ~200 lines of Python and ~200 of HTML/JS, readable in one sitting. Open an issue or send a PR.

## Star history

[![Star History Chart](https://api.star-history.com/svg?repos=wdzhwsh4067/claude-anywhere&type=Date)](https://star-history.com/#wdzhwsh4067/claude-anywhere&Date)

## License

[MIT](LICENSE). Do whatever you want; just don't blame us.

---

<div align="center">

**If this saved your account (or your commute), a ⭐ says thanks.**

</div>
