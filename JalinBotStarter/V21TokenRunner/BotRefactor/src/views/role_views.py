"""
Role selection views for the Albion Online Discord Bot.

This module provides UI components for role selection and management,
allowing users to assign game-specific roles to themselves via button interactions.
"""

import logging
from typing import Callable, Dict

import discord

logger = logging.getLogger(__name__)


class RoleSelectionView(discord.ui.View):
    """
    Discord UI View for role selection with button-based interactions.
    
    Provides buttons for each available game role (DPS, Healer, Tank, etc.),
    allowing users to assign themselves roles up to a maximum limit.
    
    This view is persistent (timeout=None) and remains active across bot restarts.
    
    Attributes:
        role_emoji_mapping: Dictionary mapping emojis to role names.
        translation_func: Function to get translated strings.
        max_roles: Maximum number of roles a user can have.
    """
    
    def __init__(
        self,
        role_emoji_mapping: Dict[str, str],
        translation_func: Callable[[str], str],
        max_roles: int = 2,
    ):
        """
        Initialize the role selection view with buttons.
        
        Args:
            role_emoji_mapping: Dictionary of {emoji: role_name}.
            translation_func: Function to get translated text.
            max_roles: Maximum roles a user can assign (default: 2).
        """
        super().__init__(timeout=None)
        self.role_emoji_mapping = role_emoji_mapping
        self.translation_func = translation_func
        self.max_roles = max_roles

        for emoji, role_name in role_emoji_mapping.items():
            button = discord.ui.Button(
                label=role_name.split(" ", 1)[1],
                emoji=emoji,
                style=discord.ButtonStyle.primary,
                custom_id=f"role_select:{role_name}",
            )
            button.callback = self.create_role_callback(role_name)
            self.add_item(button)

    def create_role_callback(self, role_name: str):
        """
        Create a callback function for a specific role button.
        
        Args:
            role_name: Name of the role to assign.
            
        Returns:
            Async callback function for button interaction.
        """
        
        async def role_callback(interaction: discord.Interaction) -> None:
            """
            Handle role button click interaction.
            
            Assigns the role to the user if they don't have it and haven't
            reached the maximum role limit. Prevents role removal via buttons.
            
            Args:
                interaction: Discord interaction object.
            """
            try:
                guild = interaction.guild
                member = interaction.user
                role = discord.utils.get(guild.roles, name=role_name)

                if not role:
                    await interaction.response.send_message(
                        f"❌ Role {role_name} not found!", ephemeral=True
                    )
                    return

                user_role_count = sum(
                    1
                    for emoji, rname in self.role_emoji_mapping.items()
                    if discord.utils.get(member.roles, name=rname)
                )

                if role in member.roles:
                    await interaction.response.send_message(
                        self.translation_func("role_button_no_removal"), ephemeral=True
                    )
                elif user_role_count >= self.max_roles:
                    await interaction.response.send_message(
                        self.translation_func("role_button_max_error"), ephemeral=True
                    )
                else:
                    await member.add_roles(role)
                    await interaction.response.send_message(
                        self.translation_func("role_button_success").format(
                            role=role.mention
                        ),
                        ephemeral=True,
                    )
                    logger.info(f"✅ Added role {role_name} to {member.name}")

            except Exception as e:
                logger.exception(f"❌ Error in role button callback: {e}")
                await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)

        return role_callback
