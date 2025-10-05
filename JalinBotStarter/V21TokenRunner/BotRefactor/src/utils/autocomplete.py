"""
Autocomplete functionality for item names with fuzzy matching
"""

import difflib
import logging
from typing import Any

from discord import app_commands

from .formatters import normalize_text

logger = logging.getLogger(__name__)


class AutocompleteManager:
    """Manages autocomplete cache and suggestions for Albion items"""

    def __init__(self):
        self.cache: dict[str, list[dict[str, str]]] = {}
        self.items_data: list[dict[str, Any]] | None = None
        self.current_language = "EN-US"

    def set_items_data(self, items_data: list[dict[str, Any]]) -> None:
        """Set the items data and rebuild cache"""
        self.items_data = items_data
        self.build_cache()

    def set_current_language(self, language: str) -> None:
        """Set the current language"""
        self.current_language = language

    def build_cache(self) -> None:
        """Build language-specific autocomplete cache with normalized names"""
        if not self.items_data:
            return

        languages = [
            "EN-US",
            "PT-BR",
            "ES-ES",
            "DE-DE",
            "FR-FR",
            "RU-RU",
            "ZH-CN",
            "JA-JP",
            "KO-KR",
        ]

        for lang in languages:
            self.cache[lang] = []

            for item in self.items_data:
                localized = item.get("LocalizedNames") or item.get("LocalizedName") or {}
                if not isinstance(localized, dict):
                    continue

                item_name = localized.get(lang) or localized.get("EN-US")
                if not item_name:
                    continue

                base_id = self._extract_base_id(item)
                if base_id:
                    self.cache[lang].append(
                        {
                            "name": item_name,
                            "normalized": normalize_text(item_name),
                            "base_id": base_id,
                        }
                    )

        logger.info(f"✅ Autocomplete cache built for {len(languages)} languages")

    def _extract_base_id(self, item: dict[str, Any]) -> str | None:
        """Extract base ID from item data"""
        if "ID" in item and isinstance(item["ID"], str) and item["ID"].startswith("T"):
            return item["ID"]

        for _k, v in item.items():
            if isinstance(v, str) and v.startswith("T"):
                return v

        return None

    def get_item_name_by_id(self, item_id: str, lang: str = "EN-US") -> str:
        """Get item name by ID in specified language"""
        base = item_id.split("@")[0]

        if not self.items_data:
            return base

        for item in self.items_data:
            found = False
            for _k, v in item.items():
                if isinstance(v, str) and v.startswith("T") and v.split("@")[0] == base:
                    found = True
                    break

            if not found:
                continue

            localized = item.get("LocalizedNames") or item.get("LocalizedName") or {}
            if isinstance(localized, dict):
                return (
                    localized.get(lang)
                    or localized.get("EN-US")
                    or next(iter(localized.values()), base)
                )

        return base

    def parse_user_input(self, user_input: str) -> tuple[str | None, str | None, int]:
        """
        Parse user input and convert to Albion item ID
        Supports formats like: "sword", "sword 5.1", "iron ore 10"

        Returns:
            (item_id, lang_code, quantity) or (None, None, qty) if not found
        """
        if not self.items_data:
            return None, None, 1

        try:
            parts = user_input.strip().split()
            if not parts:
                return None, None, 1

            qtd = 1
            if parts[-1].isdigit():
                qtd = int(parts[-1])
                parts = parts[:-1]

            tier = 4
            enchant = 0
            if parts and "." in parts[-1]:
                try:
                    t_s, e_s = parts[-1].split(".")
                    tier = int(t_s)
                    enchant = int(e_s)
                    parts = parts[:-1]
                except ValueError:
                    tier = 4
                    enchant = 0

            name_input = normalize_text(" ".join(parts))
            if not name_input:
                return None, None, qtd

            all_names = []
            for item in self.items_data:
                localized = item.get("LocalizedNames") or item.get("LocalizedName") or {}
                if not isinstance(localized, dict):
                    continue

                for lang_code, name in localized.items():
                    if name:
                        all_names.append((normalize_text(name), lang_code, item))

            close_matches = difflib.get_close_matches(
                name_input, [n for n, _, _ in all_names], n=6, cutoff=0.6
            )

            if not close_matches:
                return None, None, qtd

            for match_name in close_matches:
                for norm_name, lang_code, item in all_names:
                    if norm_name == match_name:
                        base_id = self._extract_base_id(item)
                        if not base_id:
                            continue

                        id_parts = base_id.split("_")
                        id_parts[0] = f"T{tier}"
                        final_id = "_".join(id_parts) + f"@{enchant}"
                        return final_id, lang_code, qtd

            return None, None, qtd

        except Exception:
            return None, None, 1

    def get_suggestions(
        self, user_input: str, lang: str = "EN-US", max_suggestions: int = 5
    ) -> list[str]:
        """Get item suggestions based on fuzzy matching"""
        normalized_input = normalize_text(user_input)

        if not normalized_input or lang not in self.cache:
            return []

        cache = self.cache[lang]
        normalized_names = [item["normalized"] for item in cache]

        matches = difflib.get_close_matches(
            normalized_input, normalized_names, n=max_suggestions, cutoff=0.4
        )

        suggestions = []
        for match in matches:
            for item in cache:
                if item["normalized"] == match:
                    suggestions.append(item["name"])
                    break

        return suggestions

    async def item_autocomplete(self, interaction, current: str) -> list[app_commands.Choice]:
        """
        Autocomplete for item names based on current language
        Uses fuzzy matching to suggest items even with partial/incorrect typing
        """
        if not current or len(current) < 2:
            popular_items = []
            lang_cache = self.cache.get(self.current_language, [])
            for item in lang_cache[:25]:
                popular_items.append(
                    app_commands.Choice(name=item["name"][:100], value=item["name"][:100])
                )
            return popular_items

        normalized_current = normalize_text(current)
        lang_cache = self.cache.get(self.current_language, [])

        normalized_names = [item["normalized"] for item in lang_cache]
        matches = difflib.get_close_matches(normalized_current, normalized_names, n=25, cutoff=0.3)

        choices = []
        for match in matches:
            for item in lang_cache:
                if item["normalized"] == match:
                    choices.append(
                        app_commands.Choice(name=item["name"][:100], value=item["name"][:100])
                    )
                    break
            if len(choices) >= 25:
                break

        return choices
