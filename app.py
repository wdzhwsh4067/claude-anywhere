#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""claude-anywhere — a password-gated web bridge to tmux-hosted Claude Code sessions.

Shows the live tmux pane in the browser; the input box types ONLY into the
claude prompt (not a raw shell). Window management: create/kill extra claude
windows in the bridge session and view/drive any tmux pane. History: reads
Claude Code session transcripts (the fullscreen TUI keeps its own scrollback,
so tmux capture can't see old messages).

Configuration (environment variables):
  CLAUDE_WEB_TOKEN    access token for the web UI (auto-generated if unset)
  CLAUDE_WEB_SESSION  tmux session name              (default: claude-web)
  CLAUDE_WEB_WORKDIR  directory claude runs in       (default: ~)
  CLAUDE_CMD          command that launches claude   (default: claude)
  HOST / PORT         bind address                   (default: 127.0.0.1:8091)
"""
import subprocess, os, hmac, json, re, secrets
from collections import deque
from datetime import datetime
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

TOKEN = os.environ.get("CLAUDE_WEB_TOKEN") or ""
if not TOKEN:
    TOKEN = secrets.token_urlsafe(9)
    print(f"[claude-anywhere] CLAUDE_WEB_TOKEN not set — generated for this run: {TOKEN}")
SESSION = os.environ.get("CLAUDE_WEB_SESSION", "claude-web")
DEFAULT_TARGET = f"{SESSION}:0.0"
WORKDIR = os.path.abspath(os.path.expanduser(os.environ.get("CLAUDE_WEB_WORKDIR", "~")))
# Claude Code stores transcripts under ~/.claude/projects/<path with non-alnum chars dashed>
PROJ_DIR = os.path.join(os.path.expanduser("~/.claude/projects"), re.sub(r"[^A-Za-z0-9]", "-", WORKDIR))
CLAUDE_CMD = os.environ.get("CLAUDE_CMD", "claude")
CLAUDE_LOOP = f"while true; do {CLAUDE_CMD}; sleep 2; done"
HERE = os.path.dirname(os.path.abspath(__file__))
app = FastAPI()
app.mount("/static", StaticFiles(directory=os.path.join(HERE, "static")), name="static")

def check(tok):
    if not tok or not hmac.compare_digest(tok, TOKEN):
        raise HTTPException(401, "bad token")

def tmux(*args):
    return subprocess.run(["tmux", *args], capture_output=True, text=True, timeout=10)

def list_panes():
    r = tmux("list-panes", "-a", "-F",
             "#{session_name}:#{window_index}.#{pane_index}\t#{session_name}\t#{window_index}\t#{window_name}\t#{pane_title}")
    panes = []
    for line in (r.stdout or "").splitlines():
        parts = line.split("\t")
        if len(parts) < 5:
            continue
        target, sess, widx, wname, title = parts[0], parts[1], parts[2], parts[3], parts[4]
        panes.append({
            "target": target, "session": sess, "window": int(widx or 0),
            "name": wname, "title": title,
            "manageable": sess == SESSION and int(widx or 0) > 0,
        })
    return panes

def resolve_target(target):
    """Validate a client-supplied pane target against live panes (no injection)."""
    target = (target or DEFAULT_TARGET).strip()
    for p in list_panes():
        if p["target"] == target or p["target"].rsplit(".", 1)[0] == target:
            return p["target"]
    raise HTTPException(404, "no such tmux pane")

@app.get("/api/screen")
def screen(x_token: str = Header(None), lines: int = 500, target: str = DEFAULT_TARGET):
    check(x_token)
    tgt = resolve_target(target)
    r = tmux("capture-pane", "-t", tgt, "-p", "-S", f"-{max(50, min(lines, 3000))}")
    if r.returncode != 0:
        return JSONResponse({"screen": f"[tmux error] {r.stderr}"})
    return {"screen": r.stdout, "target": tgt}

class Msg(BaseModel):
    text: str = ""
    key: str = ""   # optional special key: Enter, Escape, Up, Down, C-c, Tab
    target: str = DEFAULT_TARGET

@app.post("/api/send")
def send(m: Msg, x_token: str = Header(None)):
    check(x_token)
    tgt = resolve_target(m.target)
    if m.key:
        allowed = {"Enter","Escape","Up","Down","Left","Right","Tab","BTab","C-c","BSpace","PageUp","PageDown"}
        if m.key not in allowed: raise HTTPException(400, "key not allowed")
        tmux("send-keys", "-t", tgt, m.key)
        return {"ok": True}
    text = (m.text or "").strip()
    if not text: return {"ok": False}
    if len(text) > 8000: raise HTTPException(400, "too long")
    # send literal text then Enter (goes into claude's input box)
    tmux("send-keys", "-t", tgt, "-l", text)
    tmux("send-keys", "-t", tgt, "Enter")
    return {"ok": True}

# ── window management ────────────────────────────────────────────
@app.get("/api/windows")
def windows(x_token: str = Header(None)):
    check(x_token)
    return {"windows": list_panes(), "session": SESSION}

@app.post("/api/windows/new")
def window_new(x_token: str = Header(None)):
    check(x_token)
    used = {p["window"] for p in list_panes() if p["session"] == SESSION}
    name = "w%d" % (max(used) + 1 if used else 1)
    r = tmux("new-window", "-d", "-t", SESSION, "-n", name, "-c", WORKDIR, CLAUDE_LOOP)
    if r.returncode != 0:
        raise HTTPException(500, "tmux: " + (r.stderr or "failed"))
    for p in list_panes():
        if p["session"] == SESSION and p["name"] == name:
            return {"ok": True, "target": p["target"]}
    return {"ok": True, "target": None}

class Kill(BaseModel):
    target: str

@app.post("/api/windows/kill")
def window_kill(k: Kill, x_token: str = Header(None)):
    check(x_token)
    tgt = resolve_target(k.target)
    pane = next(p for p in list_panes() if p["target"] == tgt)
    if not pane["manageable"]:
        raise HTTPException(403, "only extra claude windows can be closed here")
    r = tmux("kill-window", "-t", f"{SESSION}:{pane['window']}")
    if r.returncode != 0:
        raise HTTPException(500, "tmux: " + (r.stderr or "failed"))
    return {"ok": True}

# ── conversation history (from Claude Code transcripts) ──────────
SID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")

def _content_text(content):
    """Extract human-readable text from a message content field."""
    if isinstance(content, str):
        return content
    out = []
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                out.append(item.get("text") or "")
    return "\n".join(t for t in out if t.strip())

@app.get("/api/history")
def history_list(x_token: str = Header(None)):
    check(x_token)
    files = []
    try:
        for fn in os.listdir(PROJ_DIR):
            if fn.endswith(".jsonl") and SID_RE.match(fn[:-6]):
                st = os.stat(os.path.join(PROJ_DIR, fn))
                files.append((fn[:-6], st.st_mtime, st.st_size))
    except FileNotFoundError:
        return {"sessions": []}
    files.sort(key=lambda x: -x[1])
    sessions = []
    for sid, mtime, size in files[:30]:
        preview = ""
        try:
            with open(os.path.join(PROJ_DIR, sid + ".jsonl"), encoding="utf-8", errors="replace") as f:
                for _ in range(80):
                    line = f.readline()
                    if not line:
                        break
                    try:
                        obj = json.loads(line)
                    except Exception:
                        continue
                    if obj.get("type") == "user":
                        txt = _content_text((obj.get("message") or {}).get("content"))
                        txt = txt.strip()
                        if txt and not txt.startswith("<"):
                            preview = txt[:140]
                            break
        except OSError:
            pass
        sessions.append({
            "id": sid, "preview": preview or "(no text preview)",
            "mtime": datetime.fromtimestamp(mtime).strftime("%m-%d %H:%M"),
            "kb": round(size / 1024),
        })
    return {"sessions": sessions}

@app.get("/api/history/{sid}")
def history_read(sid: str, x_token: str = Header(None), limit: int = 300):
    check(x_token)
    if not SID_RE.match(sid):
        raise HTTPException(400, "bad session id")
    path = os.path.join(PROJ_DIR, sid + ".jsonl")
    if not os.path.isfile(path):
        raise HTTPException(404, "no such session")
    limit = max(20, min(limit, 1000))
    msgs = deque(maxlen=limit)
    total = 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                obj = json.loads(line)
            except Exception:
                continue
            t = obj.get("type")
            if t not in ("user", "assistant"):
                continue
            txt = _content_text((obj.get("message") or {}).get("content")).strip()
            if not txt:
                continue
            if t == "user" and txt.startswith("<") and "system-reminder" in txt[:60]:
                continue
            ts = obj.get("timestamp") or ""
            ts = ts[5:16].replace("T", " ") if len(ts) >= 16 else ts
            total += 1
            msgs.append({"role": t, "time": ts, "text": txt[:12000]})
    return {"id": sid, "messages": list(msgs), "total": total, "truncated": total > limit}

@app.get("/", response_class=HTMLResponse)
def index():
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
        return f.read()

@app.get("/api/health")
def health(): return {"ok": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8091")))
