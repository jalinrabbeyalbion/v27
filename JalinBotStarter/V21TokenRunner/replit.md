# Albion Online Discord Bot

## Overview

A professional multilingual Discord bot designed specifically for Albion Online guilds. The bot provides comprehensive guild management features including real-time market price lookup from the official Albion Online API, member balance tracking with transaction logging, streamlined regear request and payment processing, automated Call-to-Arms (CTA) thread management, fine (multa) system with role-based permissions, and interactive button-based role selection. Built with discord.py 2.6.3, the bot supports 9 languages with complete translations and uses a modern slash command interface for all interactions.

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

### October 2025 - Professional Code Quality Improvements
- **Structured Logging Implementation** (Oct 3): Replaced all print() statements with Python's logging module across entire codebase. All services, commands, and views now use structured logging with appropriate log levels (INFO, WARNING, ERROR, EXCEPTION) for better monitoring and debugging
- **Enhanced Error Handling** (Oct 3): Implemented comprehensive exception handling in all command modules (market, regear, CTA, multa, setup) with specific catches for Discord permissions, validation errors, and network failures. Users now receive clear, actionable error messages in Portuguese
- **CTA Rate Limiting** (Oct 3): Added asyncio.Semaphore-based rate limiting to CTAService with MAX_CONCURRENT_OPERATIONS=3 to prevent Discord API timeouts during bulk thread creation/closure. Includes detailed feedback for partial successes and failures
- **CTA Feedback Enhancement** (Oct 3): Improved user feedback for CTA operations - users now receive clear messages when thread creation partially fails due to missing channels/roles, with success count displayed

## System Architecture

### Core Framework & Design Patterns
- **Discord Integration**: Built on discord.py 2.6.3 with slash commands (app_commands) providing a modern Discord UI/UX experience. All commands are registered via the tree.command decorator
- **Asynchronous Architecture**: Fully async design using asyncio for concurrent operations, non-blocking API calls, and responsive bot behavior
- **Modular Structure**: Organized into distinct layers following separation of concerns:
  - `src/commands/` - Command handlers grouped by functionality (balance, market, regear, CTA, multa, setup, docs, language)
  - `src/services/` - Business logic layer (BalanceService, AlbionAPI, RegearService, CTAService, MultaService, RoleService)
  - `src/database/` - Data persistence layer with Repository Pattern (BalanceRepository, MultaRepository, RoleRepository, JSONStorage)
  - `src/views/` - Discord UI components (Views, Modals, Select menus)
  - `src/utils/` - Shared utilities (translations, formatters, validators, image generation, autocomplete)
- **Dependency Injection**: AppContext class (`src/context.py`) serves as a DI container holding shared resources, configuration, and state. Services receive dependencies via constructor injection
- **Repository Pattern**: Data access abstracted through repository classes that delegate to JSONStorage, providing a single source of truth for each data domain

### Data Persistence
- **JSON-based Storage**: Lightweight file-based persistence avoiding external database dependencies:
  - `balance_data.json` - User balance tracking (user_id: amount mapping)
  - `role_selection_data.json` - Role selection message/channel IDs for persistence
  - `multa_permissions.json` - Fine system permissions (allowed users and roles)
  - `bot-language/translations.json` - Multi-language translation strings
- **In-Memory Caching**: Market items data cached in memory after HTTP fetch for fast autocomplete lookups. Items database loaded once at startup from Albion Online's official GitHub repository
- **No Database Requirement**: Architectural decision to keep deployment simple and portable without requiring PostgreSQL, MySQL, or other external databases

### Permission & Role System
- **Four-Tier Permission Model**:
  1. **Owner** - Guild owner only (bot-install, bot-delete)
  2. **Admin** - Server administrators (all commands)
  3. **Manager** - "Manager O Rebanho" role (multa commands, balance operations)
  4. **Member** - Basic users (balance-check, build-price, post-regear, role selection)
- **Fine (Multa) Permissions**: Separate permission system stored in `multa_permissions.json` allowing granular control over who can add/remove fines. Includes automatic "Multado" role assignment for negative balances
- **Role Selection System**: Button-based UI with persistent message (stored message_id/channel_id). Users can select up to 2 roles from 6 options (DPS, Healer, Tank, Support, BM, Bomb). Validates against "Multado" role conflicts

### Market Data Integration
- **Albion Online API**: Fetches live sell orders from Albion's official market API endpoints for all 6 cities (Bridgewatch, Thetford, Lymhurst, Fort Sterling, Martlock, Brecilien)
- **Items Database**: Downloads formatted items.json from `ao-data/ao-bin-dumps` GitHub repository containing item IDs, localized names in 9 languages, and metadata
- **Equivalent Item Calculation**: Generates equivalent item IDs based on total power (tier + enchantment). For example, T4.1 and T5.0 both have power level 5, so prices are fetched for both
- **Quality Filtering**: Filters out Normal (quality 1) items, only showing Good through Masterpiece qualities (2-5)
- **Price Aggregation**: Finds minimum sell price per item across all cities and qualities, grouping results by item for display

### Image Generation System
- **Multi-language Font Support**: Uses Noto Sans font family stored in `assets/fonts/` directory with language-specific variants:
  - CJK (Chinese/Japanese/Korean) - NotoSansCJK
  - Thai - NotoSansThai  
  - Arabic - NotoSansArabic
  - Default - NotoSans-Regular
- **Price Table Rendering**: Generates PNG images using Pillow library with:
  - Item icons fetched from `https://render.albiononline.com/v1/item/{item_id}.png`
  - Columns: Item name, Tier, Quality, City, Quantity, Unit Price, Total
  - Dark theme (30,30,30 background) with formatted numbers using thousands separators
  - Translated headers based on current language

### Internationalization (i18n)
- **9 Supported Languages**: EN-US, PT-BR, ES-ES, DE-DE, FR-FR, RU-RU, ZH-CN, JA-JP, KO-KR
- **Translation System**: All user-facing strings stored in `bot-language/translations.json` with key-based lookup via `T(key)` function
- **Dynamic Language Switching**: Users can change language via `/bot-language` command. Current language stored in AppContext affects all subsequent interactions
- **Quality Names**: Translated quality descriptors (Normal, Good, Outstanding, Excellent, Masterpiece) per language

### CTA (Call to Arms) Management
- **Automated Thread Creation**: Opens threads in 6 regear channels simultaneously with role mentions (⚔️ DPS, 💚 Healer, 🔵 Tank, 🟡 Support, 🐴 BM, 💣 Bomb)
- **Scheduled Auto-Close**: Threads automatically close 18 hours after creation with cleanup messages
- **CTA Grouping**: Groups threads by CTA name/label for batch closing via dropdown selection
- **Thread Tracking**: Maintains list of open CTA threads with metadata (name, creation time) for management

### Regear Payment Flow
1. User executes `/post-regear` with role (dps/healer/tank/support/bm/bomb) and optional topic selection
2. Modal displays for item input (comma-separated: "sword 5.1, t5 helmet, iron ore 10")
3. System parses input, generates equivalent IDs, fetches market prices via AlbionAPI
4. Creates price table image with icons showing total cost
5. DepositConfirmView displays with Yes/No buttons
6. On confirmation, updates balance via BalanceRepository and logs to money channel
7. Posts formatted message to selected thread with items breakdown and payment confirmation

### Balance & Transaction System
- **Balance Operations**: Add, remove, check, reset balances with confirmation dialogs for destructive operations
- **Leaderboard**: Paginated view splitting users into "Total to Pay" (negative) and "Total to Receive" (positive) categories with formatted amounts
- **Transaction Logging**: All balance changes logged to designated money channel (set via `/set-log-money`) with emoji indicators (💰 add, 💸 remove, 🎁 regear deposit)
- **Negative Balance Handling**: Automatic "Multado" role assignment when balance drops below zero, with notification in multas channel

## External Dependencies

### Third-Party Services
- **Discord API**: discord.py 2.6.3 library for Discord bot functionality and slash commands
- **Albion Online Market API**: Live market data endpoints (`https://www.albion-online-data.com/api/v2/stats/prices`)
- **Albion Item Database**: GitHub repository `ao-data/ao-bin-dumps` for items.json (item IDs, names, localization)
- **Albion Render Service**: `https://render.albiononline.com/v1/item/` for item icon images

### Python Libraries
- **aiohttp** (≥3.12.15) - Async HTTP client for API requests and icon downloads
- **Pillow** (≥11.3.0) - Image processing library for price table generation with text rendering
- **python-dotenv** (≥1.1.1) - Environment variable management for `DISCORD_BOT_TOKEN`

### File System Dependencies
- **Font Assets**: Noto Sans font family files in `assets/fonts/` directory required for multi-language text rendering
- **JSON Storage Files**: Created automatically in project root if not present (balance_data.json, role_selection_data.json, multa_permissions.json)
- **Translation Data**: `bot-language/translations.json` must be present at startup for i18n functionality

### Environment Configuration
- **Required**: `DISCORD_BOT_TOKEN` - Discord bot authentication token obtained from Discord Developer Portal
- **Optional**: All other configuration hardcoded in `src/config.py` (cities list, role emoji mapping, file paths, default language)