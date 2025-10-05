# Albion Online Discord Bot

## Overview

A professional multilingual Discord bot designed for Albion Online guilds. The bot provides comprehensive guild management features including real-time market price lookup from the official Albion Online API, member balance tracking with transaction logging, regear request and payment processing, automated Call-to-Arms (CTA) thread management, fine (multa) system with permissions, and interactive role selection. Supports 9 languages (English, Portuguese, Spanish, German, French, Russian, Chinese, Japanese, Korean) with full translation coverage.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Framework & Design Patterns

- **Discord Integration**: Built on discord.py 2.6.3 with modern slash commands (app_commands). All commands registered via tree.command decorator with role-based permission controls and autocomplete functionality for enhanced user experience.

- **Asynchronous Architecture**: Fully async design using asyncio for concurrent operations, non-blocking API calls, and responsive bot behavior. CTAService implements rate limiting via asyncio.Semaphore to prevent Discord API timeouts during bulk operations.

- **Modular Structure**: Clean separation of concerns with distinct layers:
  - `src/commands/` - Command handlers grouped by functionality (balance, market, regear, CTA, multa, setup, docs, language)
  - `src/services/` - Business logic layer (BalanceService, AlbionAPI, RegearService, CTAService, MultaService, RoleService)
  - `src/database/` - Data persistence layer with Repository Pattern (BalanceRepository, MultaRepository, RoleRepository, JSONStorage)
  - `src/views/` - Discord UI components (Views, Modals, Select menus for interactions)
  - `src/utils/` - Shared utilities (translations, formatters, validators, image generation, autocomplete, cache manager, rate limiter, debouncer)

- **Dependency Injection**: AppContext class (`src/context.py`) serves as a DI container holding shared resources (HTTP session, cache manager, rate limiter, debouncer), configuration, and application state. Services receive dependencies via constructor injection for testability and loose coupling.

- **Repository Pattern**: Data access abstracted through repository classes that delegate to JSONStorage, providing a single source of truth for each data domain (balances, multa permissions, role selection state).

- **Performance Optimizations** (October 2025 - Production Ready):
  - **Shared HTTP Session**: Single aiohttp.ClientSession reused across all API calls via AppContext to minimize connection overhead
  - **Caching System**: CacheManager with TTLCache for prices (5min), items (24h), and icons (24h) reducing API calls by ~90%
  - **Rate Limiting**: Global RateLimiter (300 req/60s) with async queue prevents API blocks and manages request bursts
  - **Anti-Spam Cooldown**: Per-user, per-command 3-second cooldown (Debouncer class) prevents duplicate executions and command spam. Stores only timestamps for efficient memory usage with automatic cleanup of old entries.
  - **Centralized Error Handling**: Decorator-based error handling available for consistent error responses across all commands
  - **Type Safety**: TypedDict definitions for service dependencies ensuring type safety at compile time

### Data Persistence

- **JSON-based Storage**: Lightweight file-based persistence avoiding external database dependencies:
  - `balance_data.json` - User balance tracking (user_id: amount mapping)
  - `role_selection_data.json` - Role selection message/channel IDs for persistence across bot restarts
  - `multa_permissions.json` - Fine system permissions (allowed users and roles)
  - `bot-language/translations.json` - Multi-language translation strings for all 9 supported languages

- **In-Memory Caching**: Market items data cached in memory after HTTP fetch from Albion Online's GitHub repository for fast autocomplete lookups. Autocomplete cache built per-language with normalized search for fuzzy matching.

- **No Database Requirement**: Architectural decision to keep deployment simple and portable without requiring PostgreSQL, MySQL, or other external databases. All persistence handled through atomic JSON file operations with error recovery.

### Permission & Role System

- **Four-Tier Permission Model**:
  1. **Owner** - Guild owner only (bot-install, bot-delete commands)
  2. **Admin** - Server administrators (all commands)
  3. **Manager** - "Manager O Rebanho" role (multa commands, balance operations)
  4. **Member** - Basic users (balance-check, build-price, post-regear, role selection)

- **Multa (Fine) Permissions**: Separate granular permission system stored in `multa_permissions.json` allowing fine-grained control over who can add/remove fines. Includes automatic "Multado" role assignment for negative balances with private thread notifications.

- **Role Selection System**: Button-based UI with persistent message (stored message_id/channel_id in JSON). Users can select up to 2 roles from 6 options (⚔️ DPS, 💚 Healer, 🔵 Tank, 🟡 Support, 🐴 BM, 💣 Bomb). Validates against Discord role limits and provides feedback.

### Image Generation & Internationalization

- **Multi-language Font Support**: Language-specific font selection from `assets/fonts/` directory using NotoSans variants (Arabic, CJK, default) for proper rendering of Chinese, Japanese, Korean, Arabic, and other scripts.

- **Dynamic Price Tables**: PIL-based image generation creating price comparison tables with item icons, fetching icons from Albion Online CDN, rendering localized headers/qualities, and supporting all 9 languages with proper font selection.

- **Translation System**: Centralized translation loading from JSON with key-based lookups, quality/header translation utilities, and fallback to EN-US for missing translations.

## External Dependencies

### Third-Party APIs

- **Albion Online Market Data API**: Live market price fetching from official API endpoints with multi-city support (Bridgewatch, Thetford, Lymhurst, Fort Sterling, Martlock, Brecilien), quality filtering (Normal, Good, Outstanding, Excellent, Masterpiece), and equivalent item calculation based on total power (tier + enchantment).

- **Albion Online Item Database**: Items JSON fetched from `ao-data/ao-bin-dumps` GitHub repository containing item IDs, localized names in 9 languages, and metadata. Downloaded once at startup and cached in memory for autocomplete.

- **Albion Online CDN**: Item icon images fetched from `https://render.albiononline.com/v1/item/{item_id}.png` for visual price tables with 24-hour caching to minimize bandwidth.

### Python Libraries

- **discord.py 2.6.3**: Discord API wrapper providing slash commands, views/modals, message components, and guild management
- **aiohttp 3.12.15+**: Async HTTP client for API requests with session pooling and timeout handling
- **Pillow 11.3.0+**: Image processing library for generating price tables and rendering multi-language text
- **python-dotenv 1.1.1+**: Environment variable management for secure token storage
- **cachetools**: TTL-based caching for price/item/icon data (implied by cache_manager.py usage)

### External Services

- **Discord Platform**: Bot hosting, slash commands, message components, role management, channel/thread creation, and webhook-like interactions
- **GitHub Raw Content**: Serving items.json database from ao-data/ao-bin-dumps repository as static file hosting
- **Albion Online CDN**: Render service for item icons with predictable URL scheme