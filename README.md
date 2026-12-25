# 🤖 TRINETRA — Remote PC Controller

<p align="center">
  <strong>🔱 Your Windows PC. Your Telegram. Your Control.</strong><br>
  A Python-powered Telegram bot for securely monitoring and managing your own Windows computer.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.14.7-blue?logo=python&logoColor=white" alt="Python 3.14.7">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/Interface-Telegram-26A5E4?logo=telegram&logoColor=white" alt="Telegram">
  <img src="https://img.shields.io/badge/Status-Development-orange" alt="Development">
</p>

---

## 🎯 About

**TRINETRA** is a Telegram-based remote PC management project built with Python.

It allows an authorized user to interact with their Windows computer through Telegram commands, without exposing a general-purpose remote command interface.

The project focuses on:

- 🔐 Access restricted to an authorized Telegram account.
- 📁 Controlled file browsing and downloads.
- 📊 System monitoring.
- 🖥️ Desktop screenshots.
- 🚀 A strict application launch allowlist.
- 🛡️ Security-conscious design.

> 🎯 **Design philosophy:** Restricted access by default. Explicit permissions. No arbitrary shell execution.

## 🚀 Features

### 📊 System Monitoring
* Computer and operating system status.
* CPU usage, RAM usage, system drive usage.
* Battery information, system uptime.

### 🖥️ Desktop Monitoring
* Capture a desktop screenshot.
* Send the screenshot through Telegram.
* Requires an interactive, logged-in Windows desktop session.

### 📂 File Management
* Browse the configured permitted directory.
* List files and folders, navigate between folders.
* Download permitted files through Telegram (configurable size limit).

### 🧰 Application Management
* Launch approved applications: Notepad, Calculator.
* No arbitrary shell commands.

### ⚡ Power Management
* Shutdown / hibernate request + confirmation workflow.
* Cancel pending power actions.
* Disabled by default in `.env.example`.

### 📊 Extended Monitoring (opt-in)
* `/processes` — Top-N processes by CPU (read-only, no kill capability).
* `/drives` — All mounted drives with total/used/free and usage %.
* `/wifi` — Connected Wi-Fi interface details (Windows only).

### 🔊 Hardware Control (opt-in)
* `/volume up|down|mute|unmute|set <0-100>` — Master volume.
* `/brightness <0-100>` — Display brightness.

### 📝 Activity Logging (opt-in)
* `/logs` — Tail the append-only activity log (written under `PC_ROOT`).

### 🚀 Auto-Start (opt-in)
* `/autostart` — Show status.
* `/autostart enable|disable` — Per-user Startup folder launcher (no registry writes).

### ⏱️ Scheduled Screenshots (opt-in)
* `/screenshot_interval <seconds>` — Repeat screenshot capture.
* `/screenshot_interval stop` — Cancel.

### 🔐 Security
* Authorized Telegram user ID verification.
* Private-chat-only command handling.
* Restricted filesystem root, path traversal protection.
* Symlink and Windows junction checks.
* Protected configuration and runtime directories.
* No `shell=True` execution.
## 🎮 Telegram Commands

| Command | Description |
|---|---|
| `/start` | Start TRINETRA |
| `/help` | Display available commands |
| `/status` | View PC and bot status |
| `/system` | View system information |
| `/screenshot` | Capture desktop screenshot |
| `/pwd` | Show current directory |
| `/ls` | List current directory |
| `/ls folder` | List a selected folder |
| `/cd folder` | Enter a folder |
| `/cd ..` | Go to parent folder |
| `/get filename` | Download a permitted file |
| `/run notepad` | Launch Notepad |
| `/run calc` | Launch Calculator |
| `/shutdown` | Request shutdown |
| `/confirm_shutdown` | Confirm shutdown |
| `/hibernate` | Request hibernation |
| `/confirm_hibernate` | Confirm hibernation |
| `/cancel_power` | Cancel pending power action |

⚠️ Power commands require their corresponding settings to be enabled. They are disabled by default in `.env.example`.

## 🏗️ Project Architecture

```text
TRINETRA/
│
├── 🤖 bot.py
├── ⚙️ config.py
├── 📦 requirements.txt
├── 🔐 .env.example
├── 🚫 .gitignore
├── 📖 README.md
│
├── modules/
│   ├── __init__.py
│   ├── applications.py
│   ├── filesystem.py
│   ├── monitoring.py
│   ├── power.py
│   └── security.py
│
└── tests/
    └── test_security.py
```

## 🛠️ Installation

### Requirements

- Windows 10 or later.
- Python 3.14.7.
- A Telegram account.
- Internet connection.

### 1️⃣ Get the project

```cmd
git clone YOUR_REPOSITORY_URL
cd TRINETRA
```

Replace `YOUR_REPOSITORY_URL` with your repository's actual Git URL.

Alternatively, download and extract the repository ZIP.

### 2️⃣ Create a virtual environment

```cmd
python -m venv .venv
.venv\Scripts\activate
```

### 3️⃣ Install dependencies

```cmd
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4️⃣ Configure TRINETRA

Copy the example configuration:

```cmd
copy .env.example .env
```

Open the configuration:

```cmd
notepad .env
```

Configure your own values:

| Setting | Purpose |
|---|---|
| `BOT_TOKEN` | Your Telegram bot token |
| `AUTHORIZED_USER_ID` | Your numeric Telegram user ID |
| `PC_ROOT` | The permitted PC folder |
| `MAX_DOWNLOAD_MB` | Maximum download size |
| `ENABLE_SCREENSHOTS` | Enable or disable screenshots |
| `ENABLE_SHUTDOWN` | Enable or disable shutdown |
| `ENABLE_HIBERNATE` | Enable or disable hibernation |

Example permitted folder:

```ini
PC_ROOT=C:\TRINETRA-DATA
```

Create that folder before starting the bot.

🔐 **Never publish your `.env` file or share your Telegram bot token.**

### 5️⃣ Start TRINETRA

```cmd
python bot.py
```

Open your Telegram bot and send:

```text
/start
```

## 🧪 Security Testing

Run the included tests:

```cmd
python -m unittest discover -s tests -v
```

Some symlink and junction tests may be skipped if Windows does not permit their creation in the current environment.

## 🗺️ Development Roadmap

Features being considered for future releases:

| Feature | Status |
|---|---|
| 📊 Extended system dashboard | 🟡 Planned |
| 💾 Drive information | 🟡 Planned |
| ⚙️ Read-only process monitor | 🟡 Planned |
| 📶 Wi-Fi connection information | 🟡 Planned |
| ⏱️ Extended uptime information | 🟡 Planned |
| 🔊 Optional volume control | 🟡 Planned |
| 🌗 Optional brightness control | 🟡 Planned |
| 📝 Improved activity logging | 🟡 Planned |
| 🚀 Optional Windows auto-start | 🟡 Planned |
| 🖥️ Local desktop management dashboard | 🔵 Future idea |

*Planned features are not currently implemented.*

## 🛡️ Security & Limitations

TRINETRA is designed for computers you own or are authorized to administer.

Important limitations:

- Python path checks are not a kernel-level filesystem sandbox.
- Local processes with sufficient permissions may still interfere with filesystem operations.
- Screenshots require an interactive desktop session.
- The computer must be awake and connected to the internet to receive Telegram commands.
- Shutdown and hibernation affect the entire computer.
- This project has not undergone an independent security audit.

Keep the bot private while developing and testing it. Use a dedicated Windows account with appropriate filesystem permissions for stronger isolation.

## 🤝 Contributing

Suggestions, bug reports and improvements are welcome.

Before contributing:

1. Keep credentials and personal information out of commits.
2. Preserve the authorization checks.
3. Do not introduce arbitrary command execution.
4. Add tests for security-sensitive changes.
5. Document new commands and configuration options.

## 💡 Inspiration

TRINETRA explores ideas from the wider open-source PC management ecosystem, including:

- [ControlMasterBot](https://github.com/HaykasarHarutyunyan/ControlMasterBot)
- [Telegram-PC-Controller-Bot](https://github.com/Nothing-dot-exe/Telegram-PC-Controller-Bot)

TRINETRA has its own implementation and security-focused design goals.

## 🏆 Project Philosophy

**MONITOR → MANAGE → PROTECT**

Built around controlled access, modular Python code and responsible PC management.

---

<p align="center">
  <strong>🤖 TRINETRA</strong><br>
  <em>One PC. One authorized operator. Controlled access.</em>
</p>
