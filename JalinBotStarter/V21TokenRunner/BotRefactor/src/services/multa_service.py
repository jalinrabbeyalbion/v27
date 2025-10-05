"""
Multa (fine) management service
"""

from typing import Any

import discord

from ..database.json_storage import JSONStorage


class MultaService:
    """Manages multa permissions and operations"""

    def __init__(self, storage: JSONStorage):
        self.storage = storage
        self.permissions: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load multa permissions from storage"""
        self.permissions = self.storage.load_multa_permissions()

    def save(self) -> bool:
        """Save multa permissions to storage"""
        return self.storage.save_multa_permissions(self.permissions)

    def has_permission(self, user: discord.Member) -> bool:
        """Check if user has permission to use multa commands"""
        if user.guild_permissions.administrator:
            return True

        for role in user.roles:
            if role.name == "Manager O Rebanho":
                return True

        return str(user.id) in self.permissions.get("allowed_users", [])

    def add_user_permission(self, user_id: int) -> None:
        """Add user permission for multa commands"""
        if "allowed_users" not in self.permissions:
            self.permissions["allowed_users"] = []

        user_id_str = str(user_id)
        if user_id_str not in self.permissions["allowed_users"]:
            self.permissions["allowed_users"].append(user_id_str)
            self.save()

    def remove_user_permission(self, user_id: int) -> None:
        """Remove user permission for multa commands"""
        if "allowed_users" not in self.permissions:
            return

        user_id_str = str(user_id)
        if user_id_str in self.permissions["allowed_users"]:
            self.permissions["allowed_users"].remove(user_id_str)
            self.save()

    def get_allowed_users(self) -> list:
        """Get list of users with multa permissions"""
        return self.permissions.get("allowed_users", [])
