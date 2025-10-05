# Albion Online Discord Bot

## Overview

A professional multilingual Discord bot designed for Albion Online guilds, providing comprehensive guild management features including real-time market prices, member balance tracking, regear payment processing, CTA (Call-to-Arms) management, fine system, and interactive role selection. Built with discord.py 2.6.3, the bot supports 9 languages and uses a fully asynchronous architecture for responsive performance.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Framework & Design Patterns

- **Discord Integration**: Built on discord.py 2.6.3 with slash commands (app_commands) providing modern Discord UI/UX. All commands are registered via tree.command decorator with role-based permission controls.

- **Asynchronous Architecture**: Fully async design using asyncio for concurrent operations, non-blocking API calls, and responsive bot behavior. CTAService implements rate limiting via asyncio.Semaphore (MAX_CONCURRENT_OPERATIONS=3) to prevent Discord API timeouts.

- **Modular Structure**: Organized into distinct layers following separation of concerns:
  - `src/commands/` - Command handlers grouped by functionality (balance, market, regear, CTA, multa, setup, docs, language)
  - `src/services/` - Business logic layer (BalanceService, AlbionAPI, RegearService, CTAService, MultaService, RoleService)
  - `src/database/` - Data persistence layer with Repository Pattern (BalanceRepository, MultaRepository, RoleRepository, JSONStorage)
  - `src/views/` - Discord UI components (Views, Modals, Select menus for interactions)
  - `src/utils/` - Shared utilities (translations, formatters, validators, image generation, autocomplete)

- **Dependency Injection**: AppContext class (`src/context.py`) serves as a DI container holding shared resources, configuration, and application state. Services receive dependencies via constructor injection, enabling testability and loose coupling.

- **Repository Pattern**: Data access abstracted through repository classes that delegate to JSONStorage, providing a single source of truth for each data domain (balances, multa permissions, role selection state).

### Data Persistence

- **JSON-based Storage**: Lightweight file-based persistence avoiding external database dependencies:
  - `balance_data.json` - User balance tracking (user_id: amount mapping)
  - `role_selection_data.json` - Role selection message/channel IDs for persistence across bot restarts
  - `multa_permissions.json` - Fine system permissions (allowed users and roles)
  - `bot-language/translations.json` - Multi-language translation strings for all 9 supported languages

- **In-Memory Caching**: Market items data cached in memory after HTTP fetch from Albion Online's GitHub repository for fast autocomplete lookups. Autocomplete cache built per-language with normalized text for fuzzy matching.

- **No Database Requirement**: Architectural decision to keep deployment simple and portable without requiring PostgreSQL, MySQL, or other external databases. All persistence handled through JSON files.

### Permission & Role System

- **Four-Tier Permission Model**:
  1. **Owner** - Guild owner only (bot-install, bot-delete commands)
  2. **Admin** - Server administrators (all commands)
  3. **Manager** - "Manager O Rebanho" role (multa commands, balance operations)
  4. **Member** - Basic users (balance-check, build-price, post-regear, role selection)

- **Multa (Fine) Permissions**: Separate permission system stored in `multa_permissions.json` allowing granular control over who can add/remove fines. Includes automatic "Multado" role assignment for users with negative balances.

- **Role Selection System**: Button-based UI with persistent message (stored message_id/channel_id). Users can select up to 2 roles from 6 options (DPS, Healer, Tank, Support, BM, Bomb). Validates against maximum role limits and provides feedback on role assignment.

### Image Generation & Internationalization

- **Multi-language Font Support**: NotoSans font family stored in `assets/fonts/` for proper rendering of text in all supported languages (Chinese, Japanese, Korean, Cyrillic, etc.). Font selection handled by `get_font_for_language()` utility.

- **Price Table Generation**: PIL (Pillow) used to generate PNG images with market price tables, item icons, and formatted data. Images created on-demand for build-price commands with language-specific headers and formatting.

- **Translation System**: Centralized translation management via `TRANSLATIONS` dictionary loaded from JSON. All user-facing text supports 9 languages: EN-US, PT-BR, ES-ES, DE-DE, FR-FR, RU-RU, ZH-CN, JA-JP, KO-KR.

## External Dependencies

### Third-Party Services & APIs

- **Albion Online Market API**: Fetches live market prices from Albion Online's official API endpoints. Supports multiple cities (Bridgewatch, Thetford, Lymhurst, Fort Sterling, Martlock, Brecilien) and quality tiers.

- **Albion Online Items Database**: Downloads item definitions from `ao-data/ao-bin-dumps` GitHub repository (items.json). Contains localized item names for all supported languages.

- **Discord Developer Portal**: Requires DISCORD_BOT_TOKEN for bot authentication. Bot must have specific permissions: Read Messages, Send Messages, Embed Links, Attach Files, Read Message History, Add Reactions, Manage Roles, Manage Channels.

### Python Dependencies

- **discord.py (>=2.6.3)**: Discord API wrapper for bot functionality
- **aiohttp (>=3.12.15)**: Async HTTP client for API requests
- **pillow (>=11.3.0)**: Image processing for price table generation
- **python-dotenv (>=1.1.1)**: Environment variable management

### Development & Testing

- **pytest**: Test framework with fixtures for unit testing services
- **unittest.mock**: Mocking for isolated testing of API calls and storage
- **GitHub Actions**: CI/CD configured for Black (code formatting), Ruff (linting), and Mypy (type checking) enforcement