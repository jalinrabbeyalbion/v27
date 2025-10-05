"""
JSON-based data persistence layer
"""

import json
import logging
import os
from typing import Any

logger = logging.getLogger(__name__)


class JSONStorage:
    """Manages JSON file-based storage for bot data"""

    def __init__(self, base_dir: str = "."):
        self.base_dir = base_dir

    def _get_filepath(self, filename: str) -> str:
        """Get full filepath for a storage file"""
        return os.path.join(self.base_dir, filename)

    def load(self, filename: str, default: Any = None) -> Any:
        """
        Load data from JSON file

        Args:
            filename: Name of the file
            default: Default value if file doesn't exist

        Returns:
            Loaded data or default value
        """
        filepath = self._get_filepath(filename)

        try:
            with open(filepath, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return default if default is not None else {}
        except json.JSONDecodeError as e:
            logger.error(f"❌ Error decoding {filename}: {e}")
            return default if default is not None else {}
        except Exception as e:
            logger.error(f"❌ Error loading {filename}: {e}")
            return default if default is not None else {}

    def save(self, filename: str, data: Any) -> bool:
        """
        Save data to JSON file

        Args:
            filename: Name of the file
            data: Data to save

        Returns:
            True if successful, False otherwise
        """
        filepath = self._get_filepath(filename)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"❌ Error saving {filename}: {e}")
            return False

    def load_role_selection(self) -> dict[str, int | None]:
        """Load role selection data"""
        data = self.load("role_selection_data.json", {})
        return {
            "message_id": data.get("message_id"),
            "channel_id": data.get("channel_id"),
        }

    def save_role_selection(self, message_id: int, channel_id: int) -> bool:
        """Save role selection data"""
        data = {"message_id": message_id, "channel_id": channel_id}
        success = self.save("role_selection_data.json", data)
        if success:
            logger.info(f"✅ Role selection data saved: message_id={message_id}, channel_id={channel_id}")
        return success

    def load_balance_data(self) -> dict[str, int]:
        """Load balance data for all users"""
        return self.load("balance_data.json", {})

    def save_balance_data(self, balance_data: dict[str, int]) -> bool:
        """Save balance data for all users"""
        return self.save("balance_data.json", balance_data)

    def load_multa_permissions(self) -> dict[str, Any]:
        """Load multa permissions data"""
        return self.load("multa_permissions.json", {})

    def save_multa_permissions(self, permissions_data: dict[str, Any]) -> bool:
        """Save multa permissions data"""
        return self.save("multa_permissions.json", permissions_data)
