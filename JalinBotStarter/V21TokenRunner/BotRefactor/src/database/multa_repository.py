"""
Multa (fine) repository for managing permission persistence.
"""

from typing import Dict, List, Optional, Any

from .json_storage import JSONStorage


class MultaRepository:
    """
    Repository for managing multa permission data persistence using JSON storage.
    
    Handles permissions for users and roles to use multa (fine) commands,
    abstracting the underlying JSON storage mechanism.
    
    Attributes:
        storage: JSONStorage instance for persistence
        _permissions: In-memory cache of permission data
    """

    def __init__(self, storage: JSONStorage):
        """
        Initialize the multa repository.
        
        Args:
            storage: JSONStorage instance for data persistence
        """
        self.storage = storage
        self._permissions: Dict[str, Any] = {}
        self.load_permissions()

    def load_permissions(self) -> Dict[str, Any]:
        """
        Load permission data from JSON storage.
        
        Returns:
            Dictionary containing permission data
        """
        self._permissions = self.storage.load_multa_permissions()
        return self._permissions.copy()

    def save_permissions(self, permissions: Dict[str, Any]) -> None:
        """
        Save permission data to JSON storage.
        
        Args:
            permissions: Dictionary containing permission data to save
        """
        self._permissions = permissions
        self.storage.save_multa_permissions(self._permissions)

    def has_permission(self, member_id: int, roles: List[str]) -> bool:
        """
        Check if a member has permission to use multa commands.
        
        Args:
            member_id: Discord member ID
            roles: List of role names the member has
            
        Returns:
            True if member has permission, False otherwise
        """
        if "Manager O Rebanho" in roles:
            return True

        allowed_users = self._permissions.get("allowed_users", [])
        if str(member_id) in allowed_users:
            return True

        allowed_roles = self._permissions.get("allowed_roles", [])
        for role in roles:
            if role in allowed_roles:
                return True

        return False

    def add_permission(
        self, member_id: Optional[int] = None, role_id: Optional[int] = None
    ) -> None:
        """
        Add permission for a member or role.
        
        Args:
            member_id: Discord member ID to grant permission (optional)
            role_id: Discord role ID to grant permission (optional)
            
        Note:
            At least one of member_id or role_id must be provided
        """
        if member_id is not None:
            if "allowed_users" not in self._permissions:
                self._permissions["allowed_users"] = []

            member_id_str = str(member_id)
            if member_id_str not in self._permissions["allowed_users"]:
                self._permissions["allowed_users"].append(member_id_str)
                self.storage.save_multa_permissions(self._permissions)

        if role_id is not None:
            if "allowed_roles" not in self._permissions:
                self._permissions["allowed_roles"] = []

            role_id_str = str(role_id)
            if role_id_str not in self._permissions["allowed_roles"]:
                self._permissions["allowed_roles"].append(role_id_str)
                self.storage.save_multa_permissions(self._permissions)

    def remove_permission(
        self, member_id: Optional[int] = None, role_id: Optional[int] = None
    ) -> None:
        """
        Remove permission from a member or role.
        
        Args:
            member_id: Discord member ID to revoke permission (optional)
            role_id: Discord role ID to revoke permission (optional)
            
        Note:
            At least one of member_id or role_id must be provided
        """
        if member_id is not None:
            if "allowed_users" in self._permissions:
                member_id_str = str(member_id)
                if member_id_str in self._permissions["allowed_users"]:
                    self._permissions["allowed_users"].remove(member_id_str)
                    self.storage.save_multa_permissions(self._permissions)

        if role_id is not None:
            if "allowed_roles" in self._permissions:
                role_id_str = str(role_id)
                if role_id_str in self._permissions["allowed_roles"]:
                    self._permissions["allowed_roles"].remove(role_id_str)
                    self.storage.save_multa_permissions(self._permissions)
