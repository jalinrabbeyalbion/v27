"""
Role selection repository for managing role selection message persistence.
"""

import logging
from typing import Optional, Tuple

from .json_storage import JSONStorage

logger = logging.getLogger(__name__)


class RoleRepository:
    """
    Repository for managing role selection data persistence using JSON storage.
    
    Stores the message ID and channel ID for the role selection interface,
    allowing the bot to track and manage the persistent role selection message.
    
    Attributes:
        storage: JSONStorage instance for persistence
        _message_id: Message ID of the role selection message
        _channel_id: Channel ID where the role selection message is posted
    """

    def __init__(self, storage: JSONStorage):
        """
        Initialize the role repository.
        
        Args:
            storage: JSONStorage instance for data persistence
        """
        self.storage = storage
        self._message_id: Optional[int] = None
        self._channel_id: Optional[int] = None
        self.load_role_selection_data()

    def load_role_selection_data(self) -> Tuple[Optional[int], Optional[int]]:
        """
        Load role selection message and channel IDs from storage.
        
        Returns:
            Tuple of (message_id, channel_id), both may be None if not set
        """
        data = self.storage.load_role_selection()
        self._message_id = data.get("message_id")
        self._channel_id = data.get("channel_id")

        if self._message_id and self._channel_id:
            logger.info(
                f"✅ Role selection data loaded: message_id={self._message_id}, "
                f"channel_id={self._channel_id}"
            )
        else:
            logger.info("ℹ️  No role selection data found - run /setup-roles to create")

        return self._message_id, self._channel_id

    def save_role_selection_data(self, message_id: int, channel_id: int) -> None:
        """
        Save role selection message and channel IDs to storage.
        
        Args:
            message_id: Discord message ID of the role selection message
            channel_id: Discord channel ID where the message is posted
        """
        self._message_id = message_id
        self._channel_id = channel_id
        self.storage.save_role_selection(message_id, channel_id)

    @property
    def message_id(self) -> Optional[int]:
        """Get the current role selection message ID."""
        return self._message_id

    @property
    def channel_id(self) -> Optional[int]:
        """Get the current role selection channel ID."""
        return self._channel_id
