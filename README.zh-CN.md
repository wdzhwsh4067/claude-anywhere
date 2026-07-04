<div align="center">

# 🧳 claude-anywhere

**把 Claude Code 装进口袋。**

账号永远待在一台固定的海外服务器上，从此不再"满世界漂移"；
而你，用任何设备的浏览器——包括手机——随时随地指挥它干活。

[![CI](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml/badge.svg)](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![后端](https://img.shields.io/badge/%E5%90%8E%E7%AB%AF-1个文件_约200行-orange.svg)](app.py)
[![前端](https://img.shields.io/badge/%E5%89%8D%E7%AB%AF-1个html_零构建-orange.svg)](index.html)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](../../pulls)

[English](README.md) · [简体中文](README.zh-CN.md)

<img src="docs/demo-zh.gif" width="840" alt="claude-anywhere 网页控制台演示"/>

</div>

---

## 为什么会有这个项目

两个痛点，一个解法。

**痛点一：封号。** Anthropic 的风控最讨厌"行踪不定"的账号：IP 天天换国家、时区语言对不上、出口是几千人共用的机房节点。哪怕你聊的全是正经工作，账号"看起来像被盗了"，就会被处理——大量封号案例里账号本身零违规，纯粹是网络环境连坐。

**痛点二：Claude Code 被锁在书桌上。** 它是个终端程序：合上笔记本，会话就断了。你没法在下班路上掏出手机派个活、吃完饭收结果。

**解法简单到有点好笑：账号不动，动的是你。**

在一台小服务器上装好 Claude Code，登录**一次**，用 tmux 让它 7×24 小时常驻；然后通过一个带口令的小网页跟它对话。在 Anthropic 看来，你的账号是模范用户：永远同一台机器、同一个 IP、同一个时区。在你看来，Claude Code 变成了一个网站：任何设备、任何网络直接打开，不需要梯子、不需要 SSH 客户端、不需要断线重连。

> 这套配置我们跑了 6 个月：**0 封号、0 警告**，还多了个新习惯——睡前躺床上派活，早上醒来收工。☕

<div align="center">
<img src="docs/mobile-zh.gif" width="300" alt="睡前手机派活，早上醒来已完成"/>
<br><sub><i>睡前手机点个任务 · Claude 在服务器上通宵干活 · 早上醒来已上线</i></sub>
</div>

## 工作原理

没有客户端、没有数据库、没有构建步骤。全部魔法就是约 200 行 Python 包了两条 tmux 命令：

```
            你 —— 手机 / 电脑 / 平板，任何网络
                          │
                          │  HTTPS + 访问口令
                          ▼
┌──────────────────── 你的服务器 ────────────────────────────┐
│                                                           │
│   app.py (FastAPI)                                        │
│     GET  /api/screen ── tmux capture-pane ──► 实时画面    │
│     POST /api/send   ── tmux send-keys   ──► 你的输入     │
│                                                           │
│   tmux 会话 "claude-web"                                  │
│     └── while true; do claude; sleep 2; done              │
│         （Claude Code 全天候待命，意外退出自动复活）      │
│                                                           │
└───────────────────────────────────────────────────────────┘
                          │
                          │  同一台机器 · 同一个 IP · 永远
                          ▼
                      Anthropic
            （看到一个无聊到无可挑剔的账号 😇）
```

浏览器每 2 秒拉取一次终端画面渲染成文本；你输入的内容被原样注入 Claude Code 自己的输入框——你接触不到裸 shell。

## 功能

- 🖥️ **实时终端画面** —— 和 SSH 看到的一模一样，但在浏览器标签页里
- 📱 **为手机优化** —— 大输入框，`Enter` / `Esc(打断)` / 方向键 / `Ctrl-C` / 选项数字全是可点按钮
- 🗂️ **多窗口** —— 一键开多个并行的 Claude Code 实例（标签页形式），用完即关
- 🕘 **完整历史浏览** —— 直接读 Claude Code 自己的会话记录文件，能回看整段过往对话（tmux 回滚看不到的，这里能看到）
- 🔐 **口令门禁** —— 常数时间比较，验证后存在你的浏览器里
- 🪶 **小得离谱** —— 一个 Python 文件 + 一个 HTML 文件，哪里不爽几分钟就能改
- ♻️ **自愈** —— tmux 循环让 Claude 意外退出后 2 秒复活；附 systemd 配置，重启也不怕

## 快速开始

在一台已安装并登录 [Claude Code](https://claude.com/claude-code) 的服务器上：

```bash
git clone https://github.com/wdzhwsh4067/claude-anywhere.git
cd claude-anywhere
./setup.sh
```

完事。脚本会检查依赖、启动 7×24 的 tmux 会话、生成访问口令并打印，然后在 `http://127.0.0.1:8091` 起服务。

<details>
<summary><b>想手动一步步来？</b></summary>

```bash
# 1. 依赖
pip install fastapi uvicorn

# 2. 让 Claude Code 常驻的 tmux 会话
tmux new-session -d -s claude-web "while true; do claude; sleep 2; done"

# 3. 控制台
export CLAUDE_WEB_TOKEN="换成一串又长又随机的口令"
python3 -m uvicorn app:app --host 127.0.0.1 --port 8091
```
</details>

### 配置项

| 环境变量 | 默认值 | 作用 |
|---|---|---|
| `CLAUDE_WEB_TOKEN` | 每次随机生成 | 网页访问口令 |
| `CLAUDE_WEB_SESSION` | `claude-web` | tmux 会话名 |
| `CLAUDE_WEB_WORKDIR` | `~` | Claude Code 的工作目录（历史记录也从这里读） |
| `CLAUDE_CMD` | `claude` | 启动 Claude Code 的命令 |
| `HOST` / `PORT` | `127.0.0.1` / `8091` | 监听地址 |

## 长期运行（准生产）

1. **重启不掉线** —— 附带两个 systemd 用户单元：
   ```bash
   cp deploy/*.service ~/.config/systemd/user/
   # 编辑 claude-anywhere.service，填入你的口令
   systemctl --user daemon-reload
   systemctl --user enable --now claude-web-tmux claude-anywhere
   loginctl enable-linger $USER
   ```
2. **域名 + HTTPS** —— 在 `127.0.0.1:8091` 前面架任意反向代理。最省心的组合：[Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/)，或者 Caddy / nginx。把网址添加到手机主屏幕，体验和 App 没区别。
3. **可选的第二道锁** —— 域名前再套一层 Cloudflare Access（免费），连登录页都要邮箱验证才能看到。

## 安全须知（务必读完）

这个网页等于**一个能在你服务器上执行命令的 AI 的遥控器**，请严肃对待：

- 默认只监听 `127.0.0.1` 是故意的，务必通过带 **HTTPS** 的反向代理对外。
- `CLAUDE_WEB_TOKEN` 设得又长又随机；域名别到处贴。
- 输入框打的字进的是 Claude Code 的对话框，不是 shell——但 Claude 本身能做的事取决于你的 Claude Code 权限设置，请有意识地配置。
- 一台服务器、一个账号、少数人用。别把一个控制台分享给一群人。

## 常见问题

**为什么不直接手机 SSH？**
你在手机 SSH 客户端里对着全屏 TUI 打过字吗？断线、误触、回不去历史。这里给你的是一个网址、一个大输入框、和 Claude Code 正好需要的那几个按键。而且：不懂 SSH 的家人同事也能直接用。

**为什么用轮询而不是 ttyd/gotty 那种 websocket 终端？**
手机上的完整终端模拟器本身就是问题所在。每 2 秒 `capture-pane` 一次，笨，但极其抗造：弱网不断、文字可选中复制。对一个你**监督**而非**狂敲**的 AI 助手来说，这是正确的取舍。

**Anthropic 允许这样用吗？**
这是你自己的账号、你自己的服务器、官方的 Claude Code CLI，以正常速度、一人对一助手地使用。这套方案的意义是让你的使用行为**更**稳定一致，而不是拿来多开转售或自动化滥用。Anthropic 的服务条款依然适用，请自行确认你的使用方式在你的情况下合规。

**新窗口里 Claude Code 出现"是否信任此文件夹"的提示？**
新窗口第一次启动会问 trust prompt——点快捷键里的 `1` 就行。那两个 `1`/`2` 按钮就是为这类选择题准备的。

**能在别的目录跑吗？**
设 `CLAUDE_WEB_WORKDIR=/path/to/project`，新窗口会在那里启动，历史浏览也读那个项目的记录。

## 参与共建

约 200 行 Python + 约 200 行 HTML/JS，一杯茶的时间就能读完，欢迎直接上 PR。想要的方向：

- [ ] xterm.js 渲染模式（轮询作为降级方案）
- [ ] Claude 干完活 / 提问时推送通知
- [ ] 界面里管理多个 tmux 会话（一个项目一个）
- [ ] PWA manifest，手机体验更像原生 App

## Star 增长曲线

[![Star History Chart](https://api.star-history.com/svg?repos=wdzhwsh4067/claude-anywhere&type=Date)](https://star-history.com/#wdzhwsh4067/claude-anywhere&Date)

## 许可证

[MIT](LICENSE)。随便用，别甩锅。

---

<div align="center">

**如果它保住了你的账号（或者解放了你的通勤时间），点个 ⭐ 吧。**

</div>
