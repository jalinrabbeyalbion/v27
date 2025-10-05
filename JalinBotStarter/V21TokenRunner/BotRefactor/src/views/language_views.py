"""
Language selection views for the Albion Online Discord Bot.

This module provides UI components for language selection and switching,
allowing users to choose their preferred language for bot interactions.
"""

from typing import Callable, Dict, List, Tuple

import discord

from ..context import AppContext


class LanguageSelect(discord.ui.Select):
    """
    Discord UI Select dropdown for language selection.
    
    Provides a dropdown menu with all available languages, allowing users
    to change the bot's language for their interactions.
    
    Attributes:
        lang_options: List of (code, label) tuples for available languages.
        translation_func: Function to get translated strings.
        set_language_func: Function to update the current language.
    """
    
    def __init__(
        self,
        lang_options: List[Tuple[str, str]],
        translation_func: Callable[[str], str],
        set_language_func: Callable[[str], None],
    ):
        """
        Initialize the language selection dropdown.
        
        Args:
            lang_options: List of (language_code, display_name) tuples.
            translation_func: Function that takes a translation key and returns translated text.
            set_language_func: Function that sets the current language globally.
        """
        options = [
            discord.SelectOption(label=label, value=code) for code, label in lang_options
        ]
        super().__init__(
            placeholder="Select a language...", min_values=1, max_values=1, options=options
        )
        self.lang_options = lang_options
        self.translation_func = translation_func
        self.set_language_func = set_language_func

    async def callback(self, interaction: discord.Interaction) -> None:
        """
        Handle language selection callback.
        
        Updates the global language setting and notifies the user.
        
        Args:
            interaction: The Discord interaction object.
        """
        selected = self.values[0]
        self.set_language_func(selected)
        display = dict(self.lang_options).get(selected, selected)
        await interaction.response.send_message(
            self.translation_func("language_changed").format(lang=display), ephemeral=True
        )


class LanguageView(discord.ui.View):
    """
    Discord UI View containing the language selection dropdown.
    
    This view wraps the LanguageSelect component and provides
    a timeout for the language selection interface.
    
    Attributes:
        timeout: Seconds before the view expires (default: 60).
    """
    
    def __init__(
        self,
        lang_options: List[Tuple[str, str]],
        translation_func: Callable[[str], str],
        set_language_func: Callable[[str], None],
    ):
        """
        Initialize the language selection view.
        
        Args:
            lang_options: List of (language_code, display_name) tuples.
            translation_func: Function that takes a translation key and returns translated text.
            set_language_func: Function that sets the current language globally.
        """
        super().__init__(timeout=60)
        self.add_item(LanguageSelect(lang_options, translation_func, set_language_func))
