"""
Documentation generation views for the Albion Online Discord Bot.

This module provides UI components for generating and displaying bot documentation
in multiple languages, creating comprehensive command guides in Discord channels.
"""

import logging
from typing import Callable, Dict, List, Tuple

import discord

logger = logging.getLogger(__name__)


class HowToUseLanguageSelect(discord.ui.Select):
    """
    Discord UI Select dropdown for documentation language selection.
    
    Provides a dropdown menu for selecting the language in which to generate
    bot documentation. Creates a dedicated channel with translated command docs.
    
    Attributes:
        lang_options: List of (code, label) tuples for available languages.
        translation_func: Function to get translated strings.
        set_language_func: Function to temporarily set language.
        get_language_func: Function to get current language.
        commands_doc_data: Dictionary containing command documentation structure.
    """
    
    def __init__(
        self,
        lang_options: List[Tuple[str, str]],
        translation_func: Callable[[str], str],
        set_language_func: Callable[[str], None],
        get_language_func: Callable[[], str],
        commands_doc_data: Dict[str, Dict[str, str]],
    ):
        """
        Initialize the documentation language selection dropdown.
        
        Args:
            lang_options: List of (language_code, display_name) tuples.
            translation_func: Function that takes a translation key and returns translated text.
            set_language_func: Function that sets the current language.
            get_language_func: Function that gets the current language.
            commands_doc_data: Dictionary with command documentation structure.
        """
        options = [
            discord.SelectOption(label=label, value=code) for code, label in lang_options
        ]
        super().__init__(
            placeholder="Select documentation language...",
            min_values=1,
            max_values=1,
            options=options,
        )
        self.lang_options = lang_options
        self.translation_func = translation_func
        self.set_language_func = set_language_func
        self.get_language_func = get_language_func
        self.commands_doc_data = commands_doc_data

    async def callback(self, interaction: discord.Interaction) -> None:
        """
        Handle documentation language selection callback.
        
        Creates or clears a documentation channel and populates it with
        translated command documentation for all bot commands.
        
        Args:
            interaction: The Discord interaction object.
        """
        try:
            await interaction.response.defer(ephemeral=True)

            selected_lang = self.values[0]

            channel_name = "📖how-to-use"
            channel = discord.utils.get(interaction.guild.text_channels, name=channel_name)

            if not channel:
                channel = await interaction.guild.create_text_channel(channel_name)
            else:
                async for message in channel.history(limit=100):
                    await message.delete()

            original_lang = self.get_language_func()
            self.set_language_func(selected_lang)

            commands_doc = {
                "bot-language": {
                    "syntax": "/bot-language",
                    "description": self.translation_func("cmd_bot_language_desc"),
                    "permission": "Everyone",
                    "example": "Use the dropdown to select your preferred language",
                },
                "balance-check": {
                    "syntax": "/balance-check [member]",
                    "description": self.translation_func("cmd_balance_check_desc"),
                    "permission": "Everyone",
                    "example": "/balance-check @user or /balance-check",
                },
                "lb": {
                    "syntax": "/lb",
                    "description": self.translation_func("cmd_lb_desc"),
                    "permission": "Everyone",
                    "example": "/lb",
                },
                "set-log-money": {
                    "syntax": "/set-log-money <channel>",
                    "description": self.translation_func("cmd_set_log_money_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/set-log-money #logs",
                },
                "balance-add": {
                    "syntax": "/balance-add <member> <amount>",
                    "description": self.translation_func("cmd_balance_add_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/balance-add @user 1000",
                },
                "balance-remove": {
                    "syntax": "/balance-remove <member> <amount>",
                    "description": self.translation_func("cmd_balance_remove_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/balance-remove @user 500",
                },
                "balance-reset": {
                    "syntax": "/balance-reset",
                    "description": self.translation_func("cmd_balance_reset_desc"),
                    "permission": "Server Owner",
                    "example": "/balance-reset",
                },
                "bot-install": {
                    "syntax": "/bot-install",
                    "description": self.translation_func("cmd_bot_install_desc"),
                    "permission": "Server Owner",
                    "example": "/bot-install",
                },
                "bot-delete": {
                    "syntax": "/bot-delete",
                    "description": self.translation_func("cmd_bot_delete_desc"),
                    "permission": "Server Owner",
                    "example": "/bot-delete",
                },
                "build-price": {
                    "syntax": "/build-price <items> [quality]",
                    "description": self.translation_func("cmd_build_price_desc"),
                    "permission": "Everyone",
                    "example": "/build-price 'INFINITY BLADE 8.1 2'",
                },
                "regear-post": {
                    "syntax": "/regear-post <role> <topic> [note]",
                    "description": self.translation_func("cmd_regear_post_desc"),
                    "permission": "Role Members",
                    "example": "/regear-post dps 'CTA Avalon' note: 'Need full set'",
                },
                "regear-pay": {
                    "syntax": "/regear-pay <member>",
                    "description": self.translation_func("cmd_regear_pay_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/regear-pay @user (then add items like: INFINITY BLADE 8.1 2)",
                },
                "cta-open": {
                    "syntax": "/cta-open <date> <time>",
                    "description": self.translation_func("cmd_cta_open_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/cta-open 25/12/2024 20:00",
                },
                "cta-close": {
                    "syntax": "/cta-close <date> <time>",
                    "description": self.translation_func("cmd_cta_close_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/cta-close 25/12/2024 20:00",
                },
                "multa-add": {
                    "syntax": "/multa-add <member> <amount> <reason>",
                    "description": self.translation_func("cmd_multa_add_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/multa-add @user 500 'Late to CTA'",
                },
                "multa-remove": {
                    "syntax": "/multa-remove <member> <amount> <reason>",
                    "description": self.translation_func("cmd_multa_remove_desc"),
                    "permission": "Admin/Manager O Rebanho",
                    "example": "/multa-remove @user 500 'Fine cancelled'",
                },
            }

            for cmd_name, cmd_info in commands_doc.items():
                embed = discord.Embed(title=f"/{cmd_name}", color=discord.Color.blue())
                embed.add_field(
                    name=self.translation_func("doc_field_syntax"),
                    value=f"`{cmd_info['syntax']}`",
                    inline=False,
                )
                embed.add_field(
                    name=self.translation_func("doc_field_description"),
                    value=cmd_info["description"],
                    inline=False,
                )
                embed.add_field(
                    name=self.translation_func("doc_field_permission"),
                    value=cmd_info["permission"],
                    inline=False,
                )
                if cmd_info.get("example"):
                    embed.add_field(
                        name=self.translation_func("doc_field_example"),
                        value=f"`{cmd_info['example']}`",
                        inline=False,
                    )

                await channel.send(embed=embed)

            await channel.send(self.translation_func("doc_update_message"))

            self.set_language_func(original_lang)

            await interaction.followup.send(
                f"✅ Documentation created in {channel.mention} ({dict(self.lang_options).get(selected_lang, selected_lang)})",
                ephemeral=True,
            )

        except Exception as e:
            logger.error(f"❌ Error in HowToUseLanguageSelect callback: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
            else:
                await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)


class HowToUseLanguageView(discord.ui.View):
    """
    Discord UI View containing the documentation language selection dropdown.
    
    This view wraps the HowToUseLanguageSelect component and provides
    a timeout for the documentation language selection interface.
    
    Attributes:
        timeout: Seconds before the view expires (default: 60).
    """
    
    def __init__(
        self,
        lang_options: List[Tuple[str, str]],
        translation_func: Callable[[str], str],
        set_language_func: Callable[[str], None],
        get_language_func: Callable[[], str],
        commands_doc_data: Dict[str, Dict[str, str]],
    ):
        """
        Initialize the documentation language selection view.
        
        Args:
            lang_options: List of (language_code, display_name) tuples.
            translation_func: Function that takes a translation key and returns translated text.
            set_language_func: Function that sets the current language.
            get_language_func: Function that gets the current language.
            commands_doc_data: Dictionary with command documentation structure.
        """
        super().__init__(timeout=60)
        self.add_item(
            HowToUseLanguageSelect(
                lang_options,
                translation_func,
                set_language_func,
                get_language_func,
                commands_doc_data,
            )
        )
