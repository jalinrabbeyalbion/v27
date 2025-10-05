"""
Application context and dependency injection container.
"""

from concurrent.futures import ThreadPoolExecutor
from typing import Optional, Dict, Any
import aiohttp

from .config import config


class AppContext:
    """Application-wide context holding shared resources and state."""

    def __init__(self):
        self.config = config
        self.executor = ThreadPoolExecutor()
        self.current_language: str = config.DEFAULT_LANGUAGE
        self.log_money_channel_id: Optional[int] = None
        self.role_selection_message_id: Optional[int] = None
        self.role_selection_channel_id: Optional[int] = None
        self.items_data: Optional[Dict[str, Any]] = None
        self.items_autocomplete_cache: Dict[str, Any] = {}

    async def create_http_session(self) -> aiohttp.ClientSession:
        """Create a new aiohttp session."""
        return aiohttp.ClientSession()

    def cleanup(self):
        """Cleanup resources."""
        self.executor.shutdown(wait=True)


# Global context instance
app_context = AppContext()
