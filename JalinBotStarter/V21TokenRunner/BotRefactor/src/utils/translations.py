"""
Translation and internationalization utilities for the Albion Online Discord Bot.

This module provides translation functions, font management for multi-language support,
and quality/header translation utilities.
"""

import json
import os
from typing import Any, Dict, List, Union

from PIL import ImageFont


def load_translations() -> Dict[str, Any]:
    """
    Load translations from the bot-language/translations.json file.
    
    The translations file contains localized strings for all supported languages,
    organized by language code (e.g., "EN-US", "PT-BR", etc.).
    
    Returns:
        Dict[str, Any]: Dictionary mapping language codes to their translation dictionaries.
        
    Raises:
        FileNotFoundError: If translations.json cannot be found.
        json.JSONDecodeError: If the translations file is not valid JSON.
        
    Example:
        >>> translations = load_translations()
        >>> translations["EN-US"]["bot_ready"]
        "🤖 Bot connected as {bot}"
    """
    file_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "bot-language",
        "translations.json",
    )
    with open(file_path, encoding="utf-8") as f:
        return json.load(f)


TRANSLATIONS = load_translations()


def get_font_for_language(lang_code: str, size: int = 20):
    """
    Get the appropriate font for rendering text in the specified language.
    
    Selects language-specific fonts from the assets/fonts directory to ensure
    proper rendering of characters in Asian and Middle Eastern languages.
    Falls back to a default font if the language-specific font is not available.
    
    Args:
        lang_code: ISO language code (e.g., "EN-US", "JA-JP", "ZH-CN", "AR").
        size: Font size in pixels. Defaults to 20.
        
    Returns:
        PIL ImageFont object for rendering text. Returns the default font if loading fails.
        
    Example:
        >>> font = get_font_for_language("JA-JP", 24)
        >>> font = get_font_for_language("EN-US", 16)
        
    Note:
        Supported language-specific fonts:
        - Japanese (JA): NotoSansJP
        - Korean (KO): NotoSansKR
        - Simplified Chinese (ZH-CN): NotoSansSC
        - Traditional Chinese (ZH-TW, ZH-HK): NotoSansTC
        - Arabic (AR): NotoSansArabic
    """
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    fonts_dir = os.path.join(project_root, "assets", "fonts")
    
    font_map = {
        "JA": "NotoSansJP-VariableFont_wght.ttf",
        "KO": "NotoSansKR-VariableFont_wght.ttf",
        "ZH": "NotoSansSC-VariableFont_wght.ttf",
        "AR": "NotoSansArabic-VariableFont_wdth,wght.ttf",
    }
    
    if lang_code.startswith("ZH-TW") or lang_code.startswith("ZH_HK"):
        candidate = os.path.join(fonts_dir, "NotoSansTC-VariableFont_wght.ttf")
        if os.path.exists(candidate):
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    
    for prefix, fname in font_map.items():
        if lang_code.startswith(prefix):
            candidate = os.path.join(fonts_dir, fname)
            if os.path.exists(candidate):
                try:
                    return ImageFont.truetype(candidate, size)
                except Exception:
                    break
    
    fallback = os.path.join(fonts_dir, "NotoSans-Italic-VariableFont_wdth,wght.ttf")
    try:
        return ImageFont.truetype(fallback, size)
    except Exception:
        return ImageFont.load_default()


def T(key: str, current_language: str = "EN-US", **kwargs) -> Union[str, List[str], Dict[str, Any]]:
    """
    Get translated text for the specified key in the current language.
    
    This is the primary translation function. It retrieves the translation for
    a given key, with automatic fallback to English if the key is not found
    in the current language. Supports string formatting with keyword arguments.
    
    Args:
        key: Translation key from translations.json (e.g., "bot_ready", "search_done").
        current_language: Current language code (e.g., "EN-US", "PT-BR"). Defaults to "EN-US".
        **kwargs: Format parameters for string interpolation (e.g., bot="MyBot", count=5).
        
    Returns:
        Union[str, List[str], Dict[str, Any]]: The translated value. Can be:
            - str: A simple translated string
            - List[str]: A list of translated strings (e.g., headers)
            - Dict[str, Any]: A dictionary of translations (e.g., qualities)
            
    Example:
        >>> T("bot_ready", "EN-US", bot="AlbionBot")
        "🤖 Bot connected as AlbionBot"
        >>> T("headers", "EN-US")
        ["ITEM", "Tier", "Quality", "City", "Qty", "Unit Price", "Total"]
        >>> T("qualities", "PT-BR")
        {"1": "Normal", "2": "Bom", ...}
        
    Note:
        If the key is not found in the current language, falls back to EN-US.
        If the translation is a string with placeholders, uses .format(**kwargs).
    """
    lang_map = TRANSLATIONS.get(current_language, TRANSLATIONS.get("EN-US", {}))
    val = lang_map.get(key, TRANSLATIONS.get("EN-US", {}).get(key, key))
    
    if isinstance(val, str):
        try:
            return val.format(**kwargs)
        except Exception:
            return val
    return val


def get_headers_translation(current_language: str = "EN-US"):
    """
    Get translated table headers for price display.
    
    Returns the list of column headers used in price comparison tables
    (e.g., "ITEM", "Tier", "Quality", "City", etc.).
    
    Args:
        current_language: Current language code. Defaults to "EN-US".
        
    Returns:
        List of translated header strings for table columns.
        
    Example:
        >>> get_headers_translation("EN-US")
        ["ITEM", "Tier", "Quality", "City", "Qty", "Unit Price", "Total"]
        >>> get_headers_translation("PT-BR")
        ["ITEM", "Nível", "Qualidade", "Cidade", "Qtd", "Preço Unit.", "Total"]
    """
    return T("headers", current_language)


def get_quality_translation(quality_number: int, current_language: str = "EN-US") -> str:
    """
    Get the translated name for an item quality level.
    
    Albion Online items have quality levels from 1-5:
    1=Normal, 2=Good, 3=Outstanding, 4=Excellent, 5=Masterpiece
    
    Args:
        quality_number: Integer quality level (1-5).
        current_language: Current language code. Defaults to "EN-US".
        
    Returns:
        str: Translated quality name. Returns the number as string if not found.
        
    Example:
        >>> get_quality_translation(5, "EN-US")
        "Masterpiece"
        >>> get_quality_translation(2, "PT-BR")
        "Bom"
        >>> get_quality_translation(99, "EN-US")
        "99"
        
    Note:
        Quality 1 (Normal) is typically excluded from price comparisons.
    """
    qualities = TRANSLATIONS.get(current_language, TRANSLATIONS["EN-US"]).get("qualities", {})
    return qualities.get(str(int(quality_number)), str(quality_number))


def get_quality_choices(current_language: str = "EN-US") -> List[Dict[str, str]]:
    """
    Get quality choices for Discord autocomplete as a list of dicts.
    
    Creates a list of quality choices for item quality selection.
    Excludes Normal (quality 1) as it's typically not used in price comparisons.
    
    Args:
        current_language: Current language code. Defaults to "EN-US".
        
    Returns:
        List of dictionaries with 'name' and 'value' keys for Discord autocomplete.
        Each dict contains the translated quality name and quality number as string.
        
    Example:
        >>> choices = get_quality_choices("EN-US")
        >>> choices[0]
        {"name": "Good", "value": "2"}
        
    Note:
        Only returns qualities > 1 (excludes Normal quality).
        Used in Discord slash command autocomplete parameters.
        The calling code must convert these to app_commands.Choice objects.
    """
    qualities = TRANSLATIONS.get(current_language, TRANSLATIONS["EN-US"]).get("qualities", {})
    return [
        {"name": name, "value": str(num)}
        for num, name in qualities.items()
        if int(num) > 1
    ]
