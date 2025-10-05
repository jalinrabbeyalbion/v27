"""
Configuration loader and environment variables management.
"""

import os
from typing import Dict, List, Tuple
import discord


class Config:
    """Centralized configuration management."""

    def __init__(self):
        self.DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN") or ""

        self.CITIES: List[str] = [
            "Bridgewatch",
            "Thetford",
            "Lymhurst",
            "Fort Sterling",
            "Martlock",
            "Brecilien",
        ]

        self.ITEMS_JSON_URL = "https://raw.githubusercontent.com/ao-data/ao-bin-dumps/refs/heads/master/formatted/items.json"

        self.ROLE_EMOJI_MAPPING: Dict[str, str] = {
            "⚔️": "⚔️ DPS",
            "💚": "💚 Healer",
            "🔵": "🔵 Tank",
            "🟡": "🟡 Support",
            "🐴": "🐴 BM",
            "💣": "💣 Bomb",
        }

        self.ROLE_SELECTION_DATA_FILE = "role_selection_data.json"
        self.BALANCE_DATA_FILE = "balance_data.json"
        self.MULTA_PERMISSIONS_FILE = "multa_permissions.json"

        self.DEFAULT_LANGUAGE = "EN-US"

        self.LANG_OPTIONS: List[Tuple[str, str]] = [
            ("EN-US", "🇺🇸 English"),
            ("PT-BR", "🇧🇷 Português"),
            ("ES-ES", "🇪🇸 Español"),
            ("DE-DE", "🇩🇪 Deutsch"),
            ("FR-FR", "🇫🇷 Français"),
            ("RU-RU", "🇷🇺 Русский"),
            ("ZH-CN", "🇨🇳 中文"),
            ("JA-JP", "🇯🇵 日本語"),
            ("KO-KR", "🇰🇷 한국어"),
        ]

        self.ROLES_CONFIG: Dict[str, discord.Color] = {
            "⚔️ DPS": discord.Color.red(),
            "💚 Healer": discord.Color.green(),
            "🟡 Support": discord.Color.gold(),
            "🔵 Tank": discord.Color.blue(),
            "🐴 BM": discord.Color.light_grey(),
            "💣 Bomb": discord.Color.dark_theme(),
            "Manager O Rebanho": discord.Color.purple(),
        }

        self.CHANNELS_CONFIG: Dict[str, str | None] = {
            "⚔️-regear-dps": "⚔️ DPS",
            "💚-regear-healer": "💚 Healer",
            "🟡-regear-support": "🟡 Support",
            "🔵-regear-tank": "🔵 Tank",
            "🐴-regear-bm": "🐴 BM",
            "💣-regear-bomb": "💣 Bomb",
            "💸-multas": None,
            "📊-balance-checker": None,
            "💰-log-money": None,
        }

    @property
    def token(self) -> str:
        """Get Discord bot token."""
        return self.DISCORD_BOT_TOKEN


config = Config()
