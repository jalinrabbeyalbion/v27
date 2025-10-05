# 📖 Albion Online Discord Bot - Complete Guide

**Welcome to the comprehensive guide for the Albion Online Discord Bot!**

This guide will walk you through everything from installation to advanced usage.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [First Run](#first-run)
5. [Command Reference](#command-reference)
6. [Advanced Features](#advanced-features)
7. [Troubleshooting](#troubleshooting)
8. [FAQ](#faq)

---

## 🔧 Prerequisites

Before you begin, make sure you have:

- **Python 3.11 or higher** installed ([Download Python](https://www.python.org/downloads/))
- **Discord Developer Account** ([Discord Developer Portal](https://discord.com/developers/applications))
- **Discord Bot Token** (see below for how to get one)
- **Administrator permissions** on your Discord server

### Getting Your Discord Bot Token

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **"New Application"** and give it a name
3. Navigate to the **"Bot"** section in the left sidebar
4. Click **"Add Bot"** and confirm
5. Under **"Token"**, click **"Reset Token"** (or "Copy" if visible)
6. **Save this token securely** - you'll need it for configuration

### Bot Permissions

When inviting the bot to your server, use these permissions:
- ✅ Read Messages/View Channels
- ✅ Send Messages
- ✅ Embed Links
- ✅ Attach Files
- ✅ Read Message History
- ✅ Add Reactions
- ✅ Manage Roles
- ✅ Manage Channels
- ✅ Create Public Threads

**Permission Integer:** `8589934592` (or use the OAuth2 URL Generator in Discord Developer Portal)

---

## 📦 Installation

### Method 1: Clone from GitHub

```bash
# Clone the repository
git clone https://github.com/jalinrabbeyalbion/v19.git
cd v19

# Install dependencies
pip install -r requirements.txt
```

### Method 2: Using uv (Recommended)

```bash
# Clone the repository
git clone https://github.com/jalinrabbeyalbion/v19.git
cd v19

# Install with uv (faster and more reliable)
uv sync
```

### Method 3: Development Mode

```bash
# For development with testing tools
pip install -e ".[dev]"
```

---

## ⚙️ Configuration

### Step 1: Create Environment File

```bash
# Copy the example environment file
cp .env.example .env
```

### Step 2: Edit .env File

Open `.env` in your text editor and add your bot token:

```bash
# .env
DISCORD_BOT_TOKEN=your_actual_discord_bot_token_here
```

⚠️ **IMPORTANT:** Never commit your `.env` file to version control!

### Step 3: (Optional) Configure Language

The bot defaults to English (EN-US), but you can set a default language:

```bash
# In .env (optional)
BOT_LANGUAGE=PT-BR  # For Portuguese
```

Available languages: `EN-US`, `PT-BR`, `ES-ES`, `DE-DE`, `FR-FR`, `RU-RU`, `ZH-CN`, `JA-JP`, `KO-KR`

---

## 🚀 First Run

### Step 1: Start the Bot

```bash
python src/main.py
```

You should see:
```
✅ items.json downloaded successfully.
✅ Autocomplete cache built for 9 languages
✅ Bot conectado como YourBotName#1234
✅ Sincronização concluída. Comandos sincronizados: 19
```

### Step 2: Install Bot Infrastructure (Server Owner Only)

In your Discord server, run:
```
/bot-install
```

This will automatically create:
- ⚔️ DPS role
- 💚 Healer role  
- 🔵 Tank role
- 🟡 Support role
- 🐴 BM (Battle Mount) role
- 💣 Bomb role
- 🎭 Role selection channel

### Step 3: Configure Log Channel

Set where balance/transaction logs should be posted:
```
/set-log-money #your-log-channel
```

### Step 4: Test Basic Commands

Try these commands to confirm everything works:
```
/bot-language          # Change bot language
/build-price sword     # Check sword prices
/balance-check         # Check your balance
```

---

## 📋 Command Reference

### 👥 Commands for Everyone

| Command | Description | Example |
|---------|-------------|---------|
| `/balance-check [member]` | Check your or another member's balance | `/balance-check @John` |
| `/lb` | Display leaderboard of all balances | `/lb` |
| `/build-price <items> [quality]` | Search Albion item prices | `/build-price sword 8.3` |
| `/how-to-use` | Generate documentation in your language | `/how-to-use` |

### 🎭 Commands for Role Members

| Command | Description | Example |
|---------|-------------|---------|
| `/regear-post <role> <topic> [files]` | Request regear (attach up to 5 images) | `/regear-post DPS "ZvZ Death" [image.png]` |

### 👑 Commands for Admins/Managers

| Command | Description | Example |
|---------|-------------|---------|
| `/set-log-money <channel>` | Set transaction log channel | `/set-log-money #logs` |
| `/balance-add <member> <amount>` | Add balance to member | `/balance-add @John 500000` |
| `/balance-remove <member> <amount>` | Remove balance from member | `/balance-remove @John 100000` |
| `/regear-pay <member>` | Process regear payment | `/regear-pay @John` |
| `/cta-open <date> <time>` | Create CTA threads | `/cta-open 25/12/2024 20:00` |
| `/cta-close` | Close CTA threads (dropdown selection) | `/cta-close` |
| `/multa-add <member> <amount> <reason>` | Apply fine to member | `/multa-add @John 50000 "No show ZvZ"` |
| `/multa-remove <member> <amount>` | Remove fine from member | `/multa-remove @John 50000` |
| `/multa-perms` | Manage multa permissions | `/multa-perms` |
| `/setup-roles` | Setup role selection channel | `/setup-roles` |

### 👨‍💼 Commands for Server Owner

| Command | Description | Example |
|---------|-------------|---------|
| `/bot-language` | Change bot language | `/bot-language` |
| `/bot-install` | Install all roles and channels | `/bot-install` |
| `/bot-delete` | Remove all bot infrastructure | `/bot-delete` |
| `/balance-reset` | Reset all balances to zero | `/balance-reset` |

---

## 🎯 Advanced Features

### Regear System

The regear system allows members to:
1. **Request regear** with `/regear-post` (attaches death screenshot)
2. Thread is created automatically
3. Admin processes payment with `/regear-pay`
4. Amount is transferred to member's balance
5. Thread is closed automatically

### CTA Management

**Opening CTA:**
```
/cta-open 25/12/2024 20:00
```
Creates threads in all regear channels with format: `CTA 25/12/2024 20:00`

**Closing CTA:**
```
/cta-close
```
Shows dropdown with all open CTAs → Select one → Automatically closes and notifies roles

### Fine System (Multa)

When you apply a fine:
```
/multa-add @Member 100000 "Missed ZvZ"
```

The bot will:
1. Deduct amount from member's balance
2. Create a private thread with the member
3. Log the fine in the configured channel
4. Apply "Multado" role if balance is negative

### Role Selection

Members can select up to 2 roles from:
- ⚔️ DPS
- 💚 Healer
- 🔵 Tank
- 🟡 Support
- 🐴 BM (Battle Mount)
- 💣 Bomb

The bot prevents selecting more than 2 roles automatically.

### Market Price Search

Advanced price search with autocomplete:
```
/build-price sword 8.3 Good
```

Features:
- Fuzzy matching (autocomplete helps find items)
- Tier and enchantment support (e.g., `8.3`)
- Quality filter (Normal, Good, Outstanding, Excellent, Masterpiece)
- Multi-city price comparison
- Visual table with item icons

---

## 🔧 Troubleshooting

### Bot is not responding to commands

**Solution:**
1. Check bot is online (green status in Discord)
2. Verify bot has proper permissions
3. Re-run `/bot-install` if commands are missing
4. Check logs for errors

### Autocomplete not working

**Solution:**
1. Wait for "Autocomplete cache built" message on startup
2. Type at least 2 characters
3. Check internet connection (downloads items.json on startup)

### Prices not showing

**Solution:**
1. Verify item name spelling
2. Try different quality settings
3. Check [Albion Online Data Project](https://www.albion-online-data.com/) status

### Permission errors

**Solution:**
1. Ensure bot role is higher than managed roles
2. Grant "Manage Roles" and "Manage Channels" permissions
3. Check channel-specific permissions

### Balance not saving

**Solution:**
1. Check file permissions in project directory
2. Verify `balance_data.json` is writable
3. Check disk space

---

## ❓ FAQ

### Q: Can I change the bot's prefix?

A: This bot uses slash commands (/) only. There's no traditional prefix.

### Q: How do I update the bot?

A: Pull latest changes from Git and restart:
```bash
git pull origin main
python src/main.py
```

### Q: Can I run multiple instances?

A: Yes, but each needs a separate bot token and Discord application.

### Q: How do I backup my data?

A: Backup these JSON files:
- `balance_data.json`
- `multa_permissions.json`
- `role_selection_data.json`

### Q: Is there a Docker version?

A: Not officially, but you can create a Dockerfile. See `Dockerfile.example` (if available).

### Q: How do I contribute?

A: See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

### Q: Can I customize commands?

A: Yes! Edit `src/main.py` and modify command definitions. Requires Python knowledge.

### Q: The bot uses too much memory

A: This is normal during startup (loading items.json). After initialization, memory usage stabilizes around 50-100MB.

---

## 📊 Architecture Diagram

```mermaid
graph TD
    A[Discord User] -->|Slash Commands| B[Discord Bot]
    B --> C[Command Handlers]
    C --> D[Services Layer]
    D --> E[Database Layer]
    D --> F[Albion API]
    E --> G[JSON Storage]
    F --> H[Market Data]
    
    style B fill:#7289da
    style D fill:#43b581
    style E fill:#faa61a
    style F fill:#f04747
```

---

## 🎓 Tips and Best Practices

1. **Regular Backups**: Backup JSON files daily
2. **Monitor Logs**: Check logs channel regularly
3. **Update Frequently**: Keep bot updated for latest features
4. **Use Roles Wisely**: Assign proper permissions to managers
5. **Test in Dev Server**: Test major changes in a development server first

---

## 📞 Support

Need help? Here's how to get support:

1. 📖 **Check this guide** - Most questions are answered here
2. 🐛 **Report bugs** - [GitHub Issues](https://github.com/jalinrabbeyalbion/v19/issues)
3. 💬 **Join Discord** - Get community support
4. 📧 **Contact maintainers** - For serious issues

---

<p align="center">
  <strong>Happy gaming! ⚔️</strong>
  <br>
  <sub>Made with ❤️ for the Albion Online community</sub>
</p>
