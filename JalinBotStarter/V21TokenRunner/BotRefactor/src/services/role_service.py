"""
Role service for managing Discord role selection and assignment.
"""

import json
import logging
from typing import Callable, Dict, List, Optional

import discord

logger = logging.getLogger(__name__)


class RoleService:
    """
    Service for managing Discord role selection and assignment.
    
    Handles role selection setup, role assignment with validation,
    and persistence of role selection configuration.
    
    Attributes:
        translation_func: Function to get translated strings
        role_emoji_mapping: Mapping of emojis to role names
        role_selection_data_file: Path to role selection data file
    """
    
    ROLE_EMOJI_MAPPING = {
        "⚔️": "⚔️ DPS",
        "💚": "💚 Healer",
        "🔵": "🔵 Tank",
        "🟡": "🟡 Support",
        "🐴": "🐴 BM",
        "💣": "💣 Bomb",
    }
    
    MULTA_ROLE_NAME = "Multado"
    MAX_ROLES_PER_USER = 2
    
    def __init__(
        self,
        translation_func: Callable[[str], str],
        role_selection_data_file: str = "role_selection_data.json",
    ):
        """
        Initialize the role service.
        
        Args:
            translation_func: Function to get translated text
            role_selection_data_file: Path to role selection persistence file
        """
        self.translation_func = translation_func
        self.role_selection_data_file = role_selection_data_file
        self.role_selection_message_id: Optional[int] = None
        self.role_selection_channel_id: Optional[int] = None
        self.load_role_selection_data()
    
    def load_role_selection_data(self) -> None:
        """
        Load role selection message and channel IDs from JSON file.
        
        Handles FileNotFoundError gracefully for first run.
        """
        try:
            with open(self.role_selection_data_file, encoding="utf-8") as f:
                data = json.load(f)
                self.role_selection_message_id = data.get("message_id")
                self.role_selection_channel_id = data.get("channel_id")
                
                if self.role_selection_message_id and self.role_selection_channel_id:
                    logger.info(
                        f"✅ Role selection data loaded: "
                        f"message_id={self.role_selection_message_id}, "
                        f"channel_id={self.role_selection_channel_id}"
                    )
                else:
                    logger.warning("⚠️  Role selection data file exists but is incomplete")
                    
        except FileNotFoundError:
            logger.info("ℹ️  No role selection data found - run /setup-roles to create")
        except json.JSONDecodeError as e:
            logger.error(f"❌ Error decoding role selection data JSON: {e}")
        except Exception as e:
            logger.error(f"❌ Error loading role selection data: {e}")
    
    def save_role_selection_data(self, message_id: int, channel_id: int) -> None:
        """
        Save role selection message and channel IDs to JSON file.
        
        Args:
            message_id: Discord message ID
            channel_id: Discord channel ID
        """
        try:
            data = {"message_id": message_id, "channel_id": channel_id}
            
            with open(self.role_selection_data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            
            self.role_selection_message_id = message_id
            self.role_selection_channel_id = channel_id
            
            logger.info(
                f"✅ Role selection data saved: "
                f"message_id={message_id}, channel_id={channel_id}"
            )
            
        except Exception as e:
            logger.error(f"❌ Error saving role selection data: {e}")
    
    async def setup_role_selection_channel(
        self,
        guild: discord.Guild,
        channel_name: str = "🎭select-your-role",
    ) -> discord.TextChannel:
        """
        Setup or get the role selection channel.
        
        Args:
            guild: Discord guild
            channel_name: Name of the role selection channel
            
        Returns:
            The role selection channel
        """
        channel = discord.utils.get(guild.text_channels, name=channel_name)
        
        if not channel:
            channel = await guild.create_text_channel(channel_name)
            logger.info(f"✅ Created role selection channel: {channel_name}")
        
        return channel
    
    async def create_role_selection_message(
        self,
        channel: discord.TextChannel,
        view: discord.ui.View,
    ) -> discord.Message:
        """
        Create the role selection embed and message.
        
        Args:
            channel: Channel to send the message to
            view: Discord UI view with role buttons
            
        Returns:
            The sent message
        """
        embed = discord.Embed(
            title=self.translation_func("role_select_button_title"),
            description=self.translation_func("role_select_button_desc"),
            color=discord.Color.blue(),
        )
        
        description_lines = []
        for emoji, role_name in self.ROLE_EMOJI_MAPPING.items():
            role = discord.utils.get(channel.guild.roles, name=role_name)
            if role:
                description_lines.append(f"{emoji} {role.mention}")
            else:
                description_lines.append(f"{emoji} @{role_name}")
        
        embed.add_field(
            name="Available Roles",
            value="\n".join(description_lines),
            inline=False
        )
        
        message = await channel.send(embed=embed, view=view)
        self.save_role_selection_data(message.id, channel.id)
        
        return message
    
    def can_assign_role(
        self,
        member: discord.Member,
        role: discord.Role,
    ) -> tuple[bool, Optional[str]]:
        """
        Check if a role can be assigned to a member.
        
        Args:
            member: Discord member
            role: Role to assign
            
        Returns:
            Tuple of (can_assign: bool, error_message: Optional[str])
        """
        # Check if member already has the role
        if role in member.roles:
            return False, self.translation_func("role_button_no_removal")
        
        # Count current game roles
        user_role_count = sum(
            1
            for emoji, rname in self.ROLE_EMOJI_MAPPING.items()
            if discord.utils.get(member.roles, name=rname)
        )
        
        # Check max roles limit
        if user_role_count >= self.MAX_ROLES_PER_USER:
            return False, self.translation_func("role_button_max_error")
        
        return True, None
    
    async def assign_role(
        self,
        member: discord.Member,
        role: discord.Role,
    ) -> None:
        """
        Assign a role to a member.
        
        Args:
            member: Discord member
            role: Role to assign
        """
        await member.add_roles(role)
        logger.info(f"✅ Added role {role.name} to {member.name}")
    
    def has_multa_role(self, member: discord.Member) -> bool:
        """
        Check if a member has the 'Multado' (fined) role.
        
        Args:
            member: Discord member to check
            
        Returns:
            True if member has Multado role, False otherwise
        """
        multa_role = discord.utils.get(member.guild.roles, name=self.MULTA_ROLE_NAME)
        if multa_role and multa_role in member.roles:
            return True
        return False
    
    async def assign_multa_role(
        self,
        member: discord.Member,
    ) -> bool:
        """
        Assign the 'Multado' role to a member.
        
        Args:
            member: Discord member to assign role to
            
        Returns:
            True if role was assigned, False if role doesn't exist
        """
        multa_role = discord.utils.get(member.guild.roles, name=self.MULTA_ROLE_NAME)
        
        if multa_role:
            await member.add_roles(multa_role)
            logger.info(f"✅ Added Multado role to {member.name}")
            return True
        
        logger.warning(f"⚠️  Multado role not found in guild")
        return False
    
    async def remove_multa_role(
        self,
        member: discord.Member,
    ) -> bool:
        """
        Remove the 'Multado' role from a member.
        
        Args:
            member: Discord member to remove role from
            
        Returns:
            True if role was removed, False if member doesn't have role
        """
        multa_role = discord.utils.get(member.guild.roles, name=self.MULTA_ROLE_NAME)
        
        if multa_role and multa_role in member.roles:
            await member.remove_roles(multa_role)
            logger.info(f"✅ Removed Multado role from {member.name}")
            return True
        
        return False
    
    def get_user_role_count(self, member: discord.Member) -> int:
        """
        Count how many game roles a user has.
        
        Args:
            member: Discord member
            
        Returns:
            Number of game roles the member has
        """
        return sum(
            1
            for emoji, rname in self.ROLE_EMOJI_MAPPING.items()
            if discord.utils.get(member.roles, name=rname)
        )
    
    def get_role_by_name(
        self,
        guild: discord.Guild,
        role_name: str,
    ) -> Optional[discord.Role]:
        """
        Get a role by name from the guild.
        
        Args:
            guild: Discord guild
            role_name: Name of the role
            
        Returns:
            Discord role or None if not found
        """
        return discord.utils.get(guild.roles, name=role_name)
