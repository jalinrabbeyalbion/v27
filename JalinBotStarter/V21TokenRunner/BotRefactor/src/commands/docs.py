"""
Documentation command for the Albion Online Discord Bot.

This module provides the /how-to-use command for generating bot documentation.
"""

import logging
from typing import Callable, List, Tuple

import discord
from discord import app_commands
from discord.ext import commands

from ..views.docs_views import HowToUseLanguageView

logger = logging.getLogger(__name__)


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register documentation commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - lang_options: List[Tuple[str, str]] - Available language options
                - translation_func: Callable[[str], str] - Translation function
                - get_current_language: Callable[[], str] - Get current language code
                - set_language_func: Callable[[str], None] - Set current language
    """
    lang_options = services["lang_options"]
    translation_func = services["translation_func"]
    get_current_language = services["get_current_language"]
    set_language_func = services["set_language_func"]

    @bot.tree.command(name="how-to-use", description="Generate bot documentation in your language")
    async def how_to_use(interaction: discord.Interaction) -> None:
        """
        Generate comprehensive bot documentation in a selected language.
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            view = HowToUseLanguageView(
                lang_options=lang_options,
                translation_func=translation_func,
                set_language_func=set_language_func,
                get_language_func=get_current_language,
                commands_doc_data={},
            )
            await interaction.response.send_message(
                translation_func("how_to_use_select_lang"), view=view, ephemeral=True
            )
        except Exception as e:
            logger.exception(f"❌ Error in how-to-use command: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
