<div align="center">

# 🧳 claude-anywhere

### 把 Claude Code 装进口袋。

**把 Claude 账号"供"在一台固定的服务器上，从此不再被封号——然后用任何设备的浏览器指挥它，手机也行。**

[![CI](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml/badge.svg)](https://github.com/wdzhwsh4067/claude-anywhere/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![后端](https://img.shields.io/badge/后端-1个文件_·_约200行-orange.svg)](app.py)
[![前端](https://img.shields.io/badge/前端-1个html_·_零构建-orange.svg)](index.html)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](../../pulls)

[English](README.md) · **简体中文**

<img src="docs/demo-zh.gif" width="840" alt="claude-anywhere 网页控制台演示"/>

</div>

> [!NOTE]
> 它不是套壳、不是转售 API、不是中转商。就是**官方的 Claude Code CLI** 跑在一个它待得舒服的地方，外加约 200 行 Python，让你能从手机够到它。你的账号、你的服务器、你的密钥。

## 目录

- [痛点](#痛点)
- [解法](#解法)
- [快速开始](#快速开始)
- [工作原理](#工作原理)
- [功能](#功能)
- [横向对比](#横向对比)
- [谁适合用](#谁适合用)
- [配置项](#配置项)
- [长期 7×24 运行](#长期-724-运行)
- [安全须知](#安全须知)
- [常见问题](#常见问题)
- [路线图](#路线图)

## 痛点

只要你在一个 Claude 官方未开放的地方用 Claude Code，这两个痛你一定懂：

> [!WARNING]
> **账号一直被封。** Anthropic 的风控专门盯"行踪不定"的账号——IP 天天换、时区和 IP 对不上、出口是几千人共用的机房节点。一旦你走代理、换网络，账号就"看起来像被盗了"。看起来像被盗的账号就会被封——哪怕你零违规。

> [!NOTE]
> **Claude Code 被锁在书桌上。** 它是个终端程序。合上笔记本，会话就没了。你没法在下班路上用手机派个活，回家吃完饭再收结果。

## 解法

**账号别动，动的是你。**

在一台小服务器上装好 Claude Code，登录**一次**，用 `tmux` 让它 7×24 小时常驻，然后通过一个带口令的小网页跟它说话。

- **在 Anthropic 看来**，你的账号成了模范用户：永远同一台机器、同一个 IP、同一个时区，没有任何可疑点。
- **在你看来**，Claude Code 就是个网站：任何设备、任何网络直接打开。不用梯子、不用 SSH 客户端、不用反复断线重连。

> [!TIP]
> 这套配置我们跑了 6 个月：**0 封号、0 警告**——还养成了一个爽到不讲理的习惯：睡前躺床上派个活，早上醒来收工。☕

<div align="center">
<img src="docs/mobile-zh.gif" width="300" alt="睡前手机派活，早上醒来已完成"/>
<br><sub><i>睡前手机点个任务 · Claude 在服务器上通宵干活 · 早上醒来已上线</i></sub>
</div>

## 快速开始

在一台已经装好并登录了 [Claude Code](https://claude.com/claude-code) 的服务器上：

```bash
git clone https://github.com/wdzhwsh4067/claude-anywhere.git
cd claude-anywhere
./setup.sh
```

就这些。`setup.sh` 会自查依赖、启动 7×24 的 `tmux` 会话、生成访问口令并打印出来，然后在 `http://127.0.0.1:8091` 起服务。浏览器打开、粘口令，搞定。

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

## 工作原理

没有客户端、没有常驻进程、没有数据库、没有构建步骤。全部魔法就是约 200 行 Python 包了两条 `tmux` 命令：

```
            你 —— 手机 / 电脑 / 平板，任何网络
                          │
                          │  HTTPS + 访问口令
                          ▼
┌──────────────────── 你的服务器 ────────────────────────────┐
│                                                            │
│   app.py (FastAPI)                                         │
│     GET  /api/screen ── tmux capture-pane ──► 实时画面     │
│     POST /api/send   ── tmux send-keys   ──► 你的输入      │
│                                                            │
│   tmux 会话 "claude-web"                                   │
│     └── while true; do claude; sleep 2; done               │
│         （Claude Code 全天候待命，意外退出自动复活）       │
│                                                            │
└────────────────────────────────────────────────────────────┘
                          │
                          │  同一台机器 · 同一个 IP · 永远
                          ▼
                      Anthropic
            （看到一个无聊到无可挑剔的账号 😇）
```

浏览器每 2 秒拉取一次终端画面渲染成文本；你输入的内容被原样注入 Claude Code 自己的输入框——你接触不到裸 shell。

## 功能

- 🖥️ **实时终端画面** —— 和 SSH 看到的一模一样，但在浏览器标签页里。
- 📱 **为手机优化** —— 大输入框；`回车` / `Esc(打断)` / 方向键 / `Ctrl-C` / 选项数字全是可点按钮。支持 PWA 安装——添加到主屏幕后像原生 App。
- 🗂️ **多窗口** —— 一键开多个并行的 Claude Code 会话（标签页形式），用完即关。
- 🕘 **完整历史浏览** —— 直接读 Claude Code 自己的会话记录文件，能回看整段过往对话（全屏 TUI 的回滚看不到，这里能看到）。
- 🔐 **口令门禁** —— 常数时间比较，验证后存在你的浏览器里。
- 🪶 **小得离谱** —— 一个 Python 文件、一个 HTML 文件。哪里不爽，几分钟就能改。
- ♻️ **自愈** —— `tmux` 循环让 Claude 意外退出后自动复活；附 systemd 配置，重启也不怕。

## 横向对比

|                          | 🧳 **claude-anywhere** | API 中转 / 转售 | 折腾代理和环境 | 手机 SSH |
|--------------------------|:----------------------:|:---------------:|:--------------:|:--------:|
| 账号不被封               |  ✅ 固定单一 IP        |  ⚠️ 风险在别人手上 |  ❌ 没完没了的猫鼠游戏 |  ✅ |
| 对话内容不外泄           |  ✅ 永不离开你的机器   |  ❌ 全程过二房东 |  ✅            |  ✅ |
| 是真正的 Claude Code（能自己干活） |  ✅ 官方 CLI |  ⚠️ 看中转实现   |  ✅            |  ✅ |
| 手机能用                 |  ✅ 为此而生           |  ✅             |  ➖ 只能浏览器 |  ❌ TUI 难用 |
| 长期花费                 |  只有 VPS（约 ¥20/月） |  每个 token 都加价 |  VPS + 付费代理 |  只有 VPS |
| 完全归你所有             |  ✅                    |  ❌ 有跑路风险   |  ✅            |  ✅ |

## 谁适合用

- 🧑‍💻 **你在用 Claude Code 且被封过号**（或正提心吊胆怕被封），想让这种折腾彻底停下来。
- 📱 **你想在手机上用 Claude** —— 路上派活，躺沙发上查结果。
- 👨‍👩‍👧 **你想把访问权分享给不懂技术的人** —— 家人或同事，永远不用学 SSH。
- 🧰 **你喜欢自己掌控工具** —— 没有中间商、没有额外订阅，一个能一口气读完的文件。

## 配置项

全部是环境变量，代码里没有需要改的地方。

| 环境变量 | 默认值 | 作用 |
|---|---|---|
| `CLAUDE_WEB_TOKEN` | 每次随机生成 | 网页访问口令 |
| `CLAUDE_WEB_SESSION` | `claude-web` | tmux 会话名 |
| `CLAUDE_WEB_WORKDIR` | `~` | Claude Code 的工作目录（历史记录也从这里读） |
| `CLAUDE_CMD` | `claude` | 启动 Claude Code 的命令 |
| `HOST` / `PORT` | `127.0.0.1` / `8091` | 监听地址 |

## 长期 7×24 运行

1. **重启不掉线** —— 附带两个 systemd 用户单元：
   ```bash
   cp deploy/*.service ~/.config/systemd/user/
   # 编辑 claude-anywhere.service，填入你的口令
   systemctl --user daemon-reload
   systemctl --user enable --now claude-web-tmux claude-anywhere
   loginctl enable-linger $USER
   ```
2. **域名 + HTTPS** —— 在 `127.0.0.1:8091` 前面架任意反向代理。最省心又靠谱的组合：[Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/)，或者 Caddy / nginx。把网址添加到手机主屏幕，体验和 App 没区别。
3. **可选的第二道锁** —— 域名前再套一层 [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/policies/access/)（免费），连登录页都要邮箱验证才能看到。

## 安全须知

> [!IMPORTANT]
> 这个网页等于**一个能在你服务器上执行命令的 AI 的遥控器**，请拿出对应的谨慎。

- 默认只监听 `127.0.0.1` 是故意的，务必通过带 **HTTPS** 的反向代理对外。
- `CLAUDE_WEB_TOKEN` 设得又长又随机；域名别到处贴。
- 输入框打的字进的是 Claude Code 的对话框，不是 shell——但 Claude 本身能做的事取决于你的 Claude Code 权限设置，请有意识地配置。
- 一台服务器、一个账号、少数可信的人。别把一个控制台丢给一群人。

## 常见问题

<details>
<summary><b>为什么不直接手机 SSH？</b></summary>

你在手机 SSH 客户端里对着全屏 TUI 打过字吗？断线、误触、回不去历史。这里给你的是一个网址、一个大输入框、和 Claude Code 正好需要的那几个按键。附赠：不懂 SSH 的家人同事也能直接用。
</details>

<details>
<summary><b>为什么用轮询而不是 ttyd/gotty 那种 websocket 终端？</b></summary>

手机上的完整终端模拟器本身就是问题所在。每 2 秒 `capture-pane` 一次，笨，但极其抗造：弱网不断、文字可选中复制。对一个你**监督**而非**狂敲**的 AI 助手来说，这是正确的取舍。
</details>

<details>
<summary><b>Anthropic 允许这样用吗？</b></summary>

这是你自己的账号、你自己的服务器、官方的 Claude Code CLI，以正常速度、一人对一助手地使用。这套方案的意义是让你的使用行为**更**稳定一致，而不是拿来多开、转售或自动化滥用。Anthropic 的服务条款依然约束你的一切使用，请自行确认你的使用方式在你的情况下合规。
</details>

<details>
<summary><b>新窗口里 Claude Code 出现"是否信任此文件夹"的提示？</b></summary>

新窗口第一次启动会问是否信任该文件夹——点快捷键里的 `1` 就行。那两个 `1` / `2` 按钮就是为这类选择题准备的。
</details>

<details>
<summary><b>能在别的目录跑吗？</b></summary>

设 `CLAUDE_WEB_WORKDIR=/path/to/project`，新窗口会在那里启动，历史浏览也读那个项目的记录。
</details>

## 路线图

- [x] 可安装的 PWA（添加到主屏幕、应用图标）
- [x] 完整会话历史浏览
- [x] 多窗口标签页
- [ ] Claude 干完活 / 提问时推送通知
- [ ] xterm.js 渲染模式（轮询作为降级方案）
- [ ] 界面里管理多个 tmux 会话（一个项目一个）

欢迎共建——约 200 行 Python + 约 200 行 HTML/JS，一杯茶的时间读完。提 issue 或直接上 PR。

## Star 增长曲线

[![Star History Chart](https://api.star-history.com/svg?repos=wdzhwsh4067/claude-anywhere&type=Date)](https://star-history.com/#wdzhwsh4067/claude-anywhere&Date)

## 许可证

[MIT](LICENSE)。随便用，别甩锅。

---

<div align="center">

**如果它保住了你的账号（或者解放了你的通勤时间），点个 ⭐ 吧。**

</div>
