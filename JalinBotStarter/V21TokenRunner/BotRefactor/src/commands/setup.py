"""
Bot setup and management commands for the Albion Online Discord Bot.

This module provides commands for installing, deleting, and configuring bot infrastructure.
"""

import logging
from typing import Callable, Optional

import discord
from discord import app_commands
from discord.ext import commands

from ..views.setup_views import BotDeleteConfirmView, BotInstallConfirmView
from ..views.role_views import RoleSelectionView

logger = logging.getLogger(__name__)


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register setup commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - role_service: Role service instance
                - translation_func: Callable[[str], str] - Translation function
                - log_channel_id_setter: Callable[[int], None] - Set log channel ID
    """
    role_service = services["role_service"]
    translation_func = services["translation_func"]
    log_channel_id_setter = services.get("log_channel_id_setter")
    auto_setup_func = services.get("auto_setup_role_selection")

    @bot.tree.command(
        name="bot-install", description="Install all bot roles and channels (Owner only)"
    )
    async def bot_install(interaction: discord.Interaction) -> None:
        """
        Install all bot infrastructure (roles, channels, categories).
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            if interaction.user.id != interaction.guild.owner_id:
                await interaction.response.send_message(
                    translation_func("only_owner_permission"), ephemeral=True
                )
                return

            roles_config = {
                "⚔️ DPS": discord.Color.red(),
                "💚 Healer": discord.Color.green(),
                "🟡 Support": discord.Color.gold(),
                "🔵 Tank": discord.Color.blue(),
                "🐴 BM": discord.Color.light_grey(),
                "💣 Bomb": discord.Color.dark_theme(),
                "Manager O Rebanho": discord.Color.purple(),
            }

            channels_config = {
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

            view = BotInstallConfirmView(
                author_id=interaction.user.id,
                translation_func=translation_func,
                roles_config=roles_config,
                channels_config=channels_config,
                auto_setup_func=auto_setup_func,
                log_channel_id_setter=log_channel_id_setter,
            )
            await interaction.response.send_message(
                translation_func("bot_install_warning"), view=view, ephemeral=True
            )
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in bot-install: {e}")
            error_msg = "❌ Bot does not have permission to create roles, channels, or send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in bot-install: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in bot-install command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @bot.tree.command(
        name="bot-delete", description="Delete all bot roles and channels (Owner only)"
    )
    async def bot_delete(interaction: discord.Interaction) -> None:
        """
        Delete all bot infrastructure (roles, channels, categories).
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            if interaction.user.id != interaction.guild.owner_id:
                await interaction.response.send_message(
                    translation_func("only_owner_permission"), ephemeral=True
                )
                return

            roles_to_delete = [
                "⚔️ DPS",
                "💚 Healer",
                "🟡 Support",
                "🔵 Tank",
                "🐴 BM",
                "💣 Bomb",
                "Manager O Rebanho",
            ]

            channels_to_delete = [
                "⚔️-regear-dps",
                "💚-regear-healer",
                "🟡-regear-support",
                "🔵-regear-tank",
                "🐴-regear-bm",
                "💣-regear-bomb",
                "💸-multas",
                "📊-balance-checker",
                "💰-log-money",
            ]

            view = BotDeleteConfirmView(
                author_id=interaction.user.id,
                translation_func=translation_func,
                roles_to_delete=roles_to_delete,
                channels_to_delete=channels_to_delete,
            )
            await interaction.response.send_message(
                translation_func("bot_delete_warning"), view=view, ephemeral=True
            )
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in bot-delete: {e}")
            error_msg = "❌ Bot does not have permission to delete roles, channels, or send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in bot-delete: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in bot-delete command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @bot.tree.command(
        name="setup-roles", description="Setup role selection channel with buttons (Admin only)"
    )
    async def setup_roles(interaction: discord.Interaction) -> None:
        """
        Setup role selection channel with button-based UI.
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            if not interaction.user.guild_permissions.administrator:
                await interaction.response.send_message(
                    translation_func("no_permission"), ephemeral=True
                )
                return

            channel_name = "🎭select-your-role"
            channel = discord.utils.get(interaction.guild.text_channels, name=channel_name)

            if not channel:
                channel = await interaction.guild.create_text_channel(channel_name)

            embed = discord.Embed(
                title=translation_func("role_select_button_title"),
                description=translation_func("role_select_button_desc"),
                color=discord.Color.blue(),
            )

            description_lines = []
            for emoji, role_name in role_service.ROLE_EMOJI_MAPPING.items():
                role = discord.utils.get(interaction.guild.roles, name=role_name)
                if role:
                    description_lines.append(f"{emoji} {role.mention}")
                else:
                    description_lines.append(f"{emoji} @{role_name}")

            embed.add_field(name="Available Roles", value="\n".join(description_lines), inline=False)

            view = RoleSelectionView(role_service.ROLE_EMOJI_MAPPING, translation_func)
            message = await channel.send(embed=embed, view=view)

            role_service.role_selection_message_id = message.id
            role_service.role_selection_channel_id = channel.id
            role_service.save_role_selection_data(message.id, channel.id)

            await interaction.response.send_message(
                translation_func("setup_roles_channel_created").format(channel=channel.mention),
                ephemeral=True,
            )

            logger.info(f"✅ Button-based role selection setup completed in {channel.name}")

        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in setup-roles: {e}")
            error_msg = "❌ Bot does not have permission to create channels or send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in setup-roles: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in setup-roles command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
