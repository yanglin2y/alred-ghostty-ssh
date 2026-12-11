# Alfred Ghostty SSH

English | [中文](#中文)

An **Alfred 6** (and Alfred 5) workflow for quickly connecting to SSH servers in **Ghostty**. Type `ssh` in Alfred, pick a server, and press Enter to open a Ghostty tab or window and log in automatically.

## Features

- **Fast Fuzzy Search & Global Hotkey**: Type `ssh` to list all servers (or `ssh test` to filter by alias, user, host, or note), or assign a global Hotkey to open the server list in one keystroke.
- **Native Ghostty Integration**: Uses Ghostty's native AppleScript API to open a new tab in the current window (or a new window), with an automatic fallback to `open -na Ghostty.app`.
- **Flexible Authentication**:
  - Automatic password login via macOS built-in `/usr/bin/expect` (auto-accepts first-time host key prompts)
  - **macOS Keychain (Recommended)**: Reference passwords securely via `keychain:<service>`
  - SSH key authentication (leave the password field empty)
- **Secure Credential Passing**: Writes credentials to a `0600` one-time temp file that `ssh_login.exp` deletes immediately upon reading — passwords never appear in CLI arguments or shell history.
- **Terminal Polish**: Handles `SIGWINCH` window resizing, sets tab titles automatically (`SSH: <alias>`), and supports modifier keys (`⌘ + ↩` for a new window, `⌥ + ↩` for a new tab).

## Installation

1. Download and double-click [Ghostty-SSH.alfredworkflow](./Ghostty-SSH.alfredworkflow) to import it into Alfred.
2. Open **Alfred Preferences → Workflows → Ghostty SSH → Configure Workflow...** and add your servers:

```text
# One server per line, separated by | (lines starting with # are comments)
# Format: alias | user@host[:port] | password (leave empty for SSH key, or keychain:service) | note (optional)
test | root@192.168.1.100:22 | your_password | Test server
prod | ubuntu@10.0.0.8:2222 | keychain:ssh-prod | Production
```

> If your password contains `|`, you can use JSON array format instead:
> `[{"name":"test","user":"root","host":"192.168.1.100","port":"22","password":"a|b","note":"Test server"}]`

### Storing Passwords in macOS Keychain (Recommended)

Run once in your terminal:

```bash
security add-generic-password -a root -s ssh-test -w 'your_password'
```

Then set the password field to `keychain:ssh-test`.

## Usage

- **Keyword**: Open Alfred and type `ssh` or `ssh test`
- **Global Hotkey**: Double-click the **Hotkey** trigger node on the workflow canvas to bind a custom shortcut (e.g., `⌥ + S` or `⌃ + ⌥ + S`) and open the SSH server list directly
- `↩`: Connect in Ghostty using your default open mode
- `⌘ + ↩`: Force open in a new Ghostty window
- `⌥ + ↩`: Force open in a new Ghostty tab

> On first run, macOS may prompt *"Alfred wants to control Ghostty"* — click **Allow**.

## Rebuild Workflow

After editing files under `workflow/`, run:

```bash
bash build.sh
```

---

## 中文

一个适用于 **Alfred 6**（及 Alfred 5）和 **Ghostty** 终端的 SSH 快速连接工作流：呼出 Alfred 输入 `ssh` 选择服务器，回车自动打开 Ghostty 标签页/窗口并自动输入密码登录。

### 功能特性

- **快速筛选与快捷键唤起**：输入 `ssh` 列出全部服务器（或 `ssh test` 按别名 / 用户名 / IP / 备注模糊筛选），也支持绑定全局快捷键一键弹出服务器列表。
- **原生 Ghostty 集成**：优先使用 Ghostty AppleScript API 在现有窗口新建标签页（或新建窗口），失败时自动回退到 `open -na Ghostty.app`。
- **支持三种认证方式**：
  - 自动密码登录（通过 macOS 自带 `/usr/bin/expect` 自动输入，首次连接自动确认主机指纹）
  - **macOS 钥匙串（推荐）**：`keychain:<service>` 动态读取，无需明文保存密码
  - SSH 密钥免密登录（密码栏留空即可）
- **安全凭证传递**：密码通过 `0600` 权限的一次性临时文件传递，`ssh_login.exp` 读取后立即销毁，不留在命令行参数或 shell 历史中。
- **终端体验**：支持 `SIGWINCH` 窗口大小同步、自动设置 Tab 标题（`SSH: <别名>`）、快捷键切换打开方式（`⌘ + ↩` 新窗口 / `⌥ + ↩` 新标签页）。

### 安装

1. 下载并双击 [Ghostty-SSH.alfredworkflow](./Ghostty-SSH.alfredworkflow) 导入 Alfred。
2. 在 **Alfred Preferences → Workflows → Ghostty SSH → Configure Workflow...** 中配置服务器列表：

```text
# 每行一台服务器，用 | 分隔（# 开头为注释）
# 格式：别名 | 用户名@主机[:端口] | 密码(留空走SSH密钥，或写 keychain:服务名) | 备注(可选)
test | root@192.168.1.100:22 | your_password | 测试服务器
prod | ubuntu@10.0.0.8:2222 | keychain:ssh-prod | 生产环境
```

> 若密码包含 `|` 字符，也可直接在配置框中使用 JSON 数组格式：
> `[{"name":"test","user":"root","host":"192.168.1.100","port":"22","password":"a|b","note":"测试服务器"}]`

#### 使用 macOS 钥匙串保存密码（推荐）

在终端运行一次：

```bash
security add-generic-password -a root -s ssh-test -w '你的密码'
```

然后在服务器列表的密码栏填写 `keychain:ssh-test` 即可。

### 使用方法

- **关键词唤起**：呼出 Alfred，输入 `ssh` 或 `ssh test`
- **快捷键唤起**：在工作流画布中双击最左侧的 **Hotkey** 节点，录入你习惯的全局快捷键（如 `⌥ + S` 或 `⌃ + ⌥ + S`），之后随时按下快捷键即可直接弹出服务器列表
- `↩`：按默认配置打开 Ghostty 并自动登录
- `⌘ + ↩`：强制在 Ghostty 新窗口打开
- `⌥ + ↩`：强制在 Ghostty 新标签页打开

> 首次运行时，macOS 可能会提示「Alfred 想要控制 Ghostty」，点击允许即可。

### 重新打包

修改 `workflow/` 下的源码后，执行以下命令即可重新生成 `Ghostty-SSH.alfredworkflow`：

```bash
bash build.sh
```
