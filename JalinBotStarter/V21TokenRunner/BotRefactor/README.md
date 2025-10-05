<p align="center">
  <img src="https://img.shields.io/badge/version-19.0.0-blue?style=for-the-badge" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.11+-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/discord.py-2.6.3-7289da?style=for-the-badge&logo=discord&logoColor=white" alt="Discord.py" />
  <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="License" />
  <img src="https://img.shields.io/badge/code_style-black-000000?style=for-the-badge" alt="Code Style" />
</p>

<h1 align="center">⚔️ Albion Online Discord Bot ⚔️</h1>

<p align="center">
  <strong>Professional multilingual Discord bot for Albion Online guilds</strong>
  <br>
  Complete regear, balance, CTA and fine management system
</p>

---

## ✨ Features

- 🔍 **Real-time Market Prices** - Live Albion Online market data
- 💰 **Balance Management** - Track member balances and transactions  
- 🎯 **Regear System** - Streamlined regear request and payment processing
- 📅 **CTA Management** - Automated Call-to-Arms thread creation
- 🌐 **Multilingual** - 9 languages with full translations
- 🎭 **Role Selection** - Interactive button-based role system
- 💸 **Fine System** - Automated fine management with notifications

## 🚀 Quick Start

```bash
# Clone repository
git clone https://github.com/jalinrabbeyalbion/v19.git
cd v19

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your DISCORD_BOT_TOKEN

# Run bot
python src/main.py
```

## 📚 Documentation

**For detailed setup instructions, command reference, and examples:**  
➡️ **[READ THE HOW_TO_USE.md GUIDE](docs/HOW_TO_USE.md)**

## 🛠️ Technology Stack

- **Python 3.11** - Core language
- **discord.py 2.6.3** - Discord API wrapper
- **aiohttp** - Async HTTP client  
- **Pillow** - Image processing
- **Black, Ruff, Mypy** - Code quality tools
- **Pytest** - Testing framework

## 🌍 Supported Languages

| Language | Code | Status |
|----------|------|--------|
| 🇺🇸 English | EN-US | ✅ |
| 🇧🇷 Português | PT-BR | ✅ |
| 🇪🇸 Español | ES-ES | ✅ |
| 🇩🇪 Deutsch | DE-DE | ✅ |
| 🇫🇷 Français | FR-FR | ✅ |
| 🇷🇺 Русский | RU-RU | ✅ |
| 🇨🇳 中文 | ZH-CN | ✅ |
| 🇯🇵 日本語 | JA-JP | ✅ |
| 🇰🇷 한국어 | KO-KR | ✅ |

## 🏗️ Project Structure

```
albion-discord-bot/
├── src/
│   ├── main.py              # Main bot entry point
│   ├── config.py            # Configuration management
│   ├── commands/            # Discord command handlers
│   ├── services/            # Business logic services
│   ├── database/            # Data persistence layer
│   └── utils/               # Utility functions
├── bot-language/            # Translation files
├── assets/                  # Fonts and resources
├── tests/                   # Test suite
├── docs/                    # Documentation
└── .github/workflows/       # CI/CD pipelines
```

## 🧪 Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Format code
black src/

# Lint code
ruff check src/

# Type check
mypy src/

# Run tests
pytest tests/
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 💬 Support

- 📖 [Full Documentation](docs/HOW_TO_USE.md)
- 🐛 [Report Issues](https://github.com/jalinrabbeyalbion/v19/issues)
- 💬 [Discord Server](https://discord.gg/your-server)

---

<p align="center">
  Made with ❤️ for the Albion Online community
  <br>
  <sub>Developed and maintained by O Rebanho Guild</sub>
</p>
