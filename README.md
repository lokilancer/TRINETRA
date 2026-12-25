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
| `/processes` | Top-N processes by CPU (read-only) |
| `/drives` | Drive usage information |
| `/wifi` | Wi-Fi interface information |
| `/volume up\|down\|mute\|unmute\|set <0-100>` | Master volume control |
| `/brightness <0-100>` | Display brightness |
| `/logs` | Tail activity log |
| `/autostart [enable\|disable]` | Manage auto-start |
| `/screenshot_interval <seconds\|stop>` | Scheduled screenshots |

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
│   ├── security.py
│   ├── audio.py
│   ├── display.py
│   ├── activity_log.py
│   └── autostart.py
│
└── tests/
    ├── test_security.py
    └── test_extended_features.py
