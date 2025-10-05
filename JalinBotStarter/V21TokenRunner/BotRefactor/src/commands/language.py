"""
Language selection command for the Albion Online Discord Bot.

This module provides the /bot-language command for changing the bot's language.
"""

import logging
from typing import Callable

import discord
from discord import app_commands
from discord.ext import commands

from ..views.language_views import LanguageView

logger = logging.getLogger(__name__)


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register language commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - lang_options: List[Tuple[str, str]] - Available language options
                - translation_func: Callable[[str], str] - Translation function
                - set_language_func: Callable[[str], None] - Function to set current language
    """
    lang_options = services["lang_options"]
    translation_func = services["translation_func"]
    set_language_func = services["set_language_func"]
    
    @bot.tree.command(name="bot-language", description="Select bot language")
    async def bot_language(interaction: discord.Interaction) -> None:
        """
        Open language selection menu for the user.
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            view = LanguageView(lang_options, translation_func, set_language_func)
            await interaction.response.send_message(
                translation_func("language_select_prompt"),
                view=view,
                ephemeral=True,
            )
        except Exception as e:
            logger.exception(f"❌ Error in bot-language command: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
            else:
                await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)
