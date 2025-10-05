"""
Bot setup and management views for the Albion Online Discord Bot.

This module provides UI components for installing and deleting bot infrastructure,
including roles, channels, and categories.
"""

import logging
from typing import Callable, Dict, List, Optional

import discord

logger = logging.getLogger(__name__)


class BotInstallConfirmView(discord.ui.View):
    """
    Confirmation view for installing bot infrastructure.
    
    Provides Confirm/Cancel buttons for the bot installation process,
    which creates all necessary roles, channels, and categories.
    
    Attributes:
        author_id: Discord ID of the user who initiated the command.
        translation_func: Function to get translated strings.
        roles_config: Dictionary mapping role names to their colors.
        channels_config: Dictionary mapping channel names to their associated roles.
        auto_setup_func: Optional function to auto-setup role selection.
        log_channel_id_setter: Optional function to set log channel ID.
    """
    
    def __init__(
        self,
        author_id: int,
        translation_func: Callable[[str], str],
        roles_config: Dict[str, discord.Color],
        channels_config: Dict[str, Optional[str]],
        auto_setup_func: Optional[Callable] = None,
        log_channel_id_setter: Optional[Callable[[int], None]] = None,
    ):
        """
        Initialize the bot install confirmation view.
        
        Args:
            author_id: Discord ID of the command author.
            translation_func: Function to get translated text.
            roles_config: Dictionary of {role_name: color}.
            channels_config: Dictionary of {channel_name: role_name or None}.
            auto_setup_func: Optional async function to auto-setup role selection.
            log_channel_id_setter: Optional function to set global log channel ID.
        """
        super().__init__(timeout=60)
        self.author_id = author_id
        self.translation_func = translation_func
        self.roles_config = roles_config
        self.channels_config = channels_config
        self.auto_setup_func = auto_setup_func
        self.log_channel_id_setter = log_channel_id_setter

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """
        Check if the user is authorized to use this view.
        
        Args:
            interaction: Discord interaction object.
            
        Returns:
            True if authorized, False otherwise.
        """
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                self.translation_func("only_command_author_buttons"), ephemeral=True
            )
            return False
        return True

    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.green)
    async def confirm(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Confirm button callback - installs all bot infrastructure.
        
        Creates roles, category, and channels according to configuration.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild

        created_roles = {}
        roles_count = 0

        for role_name, color in self.roles_config.items():
            role = discord.utils.get(guild.roles, name=role_name)
            if not role:
                role = await guild.create_role(name=role_name, color=color)
                roles_count += 1
            created_roles[role_name] = role

        category = discord.utils.get(guild.categories, name="Bank")
        if not category:
            category = await guild.create_category("Bank")

        channels_count = 0
        for channel_name, role_name in self.channels_config.items():
            existing_channel = discord.utils.get(guild.text_channels, name=channel_name)
            if not existing_channel:
                overwrites = {
                    guild.default_role: discord.PermissionOverwrite(view_channel=False)
                }
                if role_name:
                    overwrites[created_roles[role_name]] = discord.PermissionOverwrite(
                        view_channel=True
                    )
                else:
                    overwrites[guild.default_role] = discord.PermissionOverwrite(
                        view_channel=True
                    )
                new_channel = await category.create_text_channel(
                    channel_name, overwrites=overwrites
                )
                channels_count += 1

                if channel_name == "💰-log-money" and self.log_channel_id_setter:
                    self.log_channel_id_setter(new_channel.id)

        if self.auto_setup_func:
            await self.auto_setup_func()

        await interaction.followup.send(
            self.translation_func("bot_install_confirm").format(
                roles_count=roles_count, channels_count=channels_count
            ),
            ephemeral=True,
        )
        self.stop()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.red)
    async def cancel(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Cancel button callback - aborts the installation.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        await interaction.response.send_message(
            self.translation_func("bot_install_cancelled"), ephemeral=True
        )
        self.stop()


class BotDeleteConfirmView(discord.ui.View):
    """
    Confirmation view for deleting bot infrastructure.
    
    Provides Confirm/Cancel buttons for the bot deletion process,
    which removes all bot-created roles, channels, and categories.
    
    Attributes:
        author_id: Discord ID of the user who initiated the command.
        translation_func: Function to get translated strings.
        roles_to_delete: List of role names to delete.
        channels_to_delete: List of channel names to delete.
    """
    
    def __init__(
        self,
        author_id: int,
        translation_func: Callable[[str], str],
        roles_to_delete: List[str],
        channels_to_delete: List[str],
    ):
        """
        Initialize the bot delete confirmation view.
        
        Args:
            author_id: Discord ID of the command author.
            translation_func: Function to get translated text.
            roles_to_delete: List of role names to delete.
            channels_to_delete: List of channel names to delete.
        """
        super().__init__(timeout=60)
        self.author_id = author_id
        self.translation_func = translation_func
        self.roles_to_delete = roles_to_delete
        self.channels_to_delete = channels_to_delete

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """
        Check if the user is authorized to use this view.
        
        Args:
            interaction: Discord interaction object.
            
        Returns:
            True if authorized, False otherwise.
        """
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                self.translation_func("only_command_author_buttons"), ephemeral=True
            )
            return False
        return True

    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.danger)
    async def confirm(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Confirm button callback - deletes all bot infrastructure.
        
        Removes roles, channels, and categories according to configuration.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild

        roles_count = 0
        for role_name in self.roles_to_delete:
            role = discord.utils.get(guild.roles, name=role_name)
            if role:
                try:
                    await role.delete()
                    roles_count += 1
                except Exception as e:
                    logger.error(f"Error deleting role {role_name}: {e}")

        channels_count = 0
        for channel_name in self.channels_to_delete:
            channel = discord.utils.get(guild.text_channels, name=channel_name)
            if channel:
                try:
                    await channel.delete()
                    channels_count += 1
                except Exception as e:
                    logger.error(f"Error deleting channel {channel_name}: {e}")

        category = discord.utils.get(guild.categories, name="Bank")
        if category:
            try:
                await category.delete()
            except Exception as e:
                logger.error(f"Error deleting category Bank: {e}")

        await interaction.followup.send(
            self.translation_func("bot_delete_confirm").format(
                roles_count=roles_count, channels_count=channels_count
            ),
            ephemeral=True,
        )
        self.stop()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.gray)
    async def cancel(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Cancel button callback - aborts the deletion.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        await interaction.response.send_message(
            self.translation_func("bot_delete_cancelled"), ephemeral=True
        )
        self.stop()
