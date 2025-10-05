"""
Application context and dependency injection container.
"""

from concurrent.futures import ThreadPoolExecutor
from typing import Optional, Dict, Any
import aiohttp

from .config import config
from .utils.cache_manager import CacheManager
from .utils.rate_limiter import RateLimiter
from .utils.debouncer import Debouncer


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
        
        self.http_session: Optional[aiohttp.ClientSession] = None
        self.cache_manager = CacheManager()
        self.rate_limiter = RateLimiter(max_requests=300, time_window=60)
        self.debouncer = Debouncer(debounce_time=3)

    async def get_http_session(self) -> aiohttp.ClientSession:
        """Get or create shared HTTP session for optimal performance."""
        if self.http_session is None or self.http_session.closed:
            self.http_session = aiohttp.ClientSession()
        return self.http_session

    async def cleanup(self):
        """Cleanup resources."""
        self.executor.shutdown(wait=True)
        
        if self.http_session and not self.http_session.closed:
            await self.http_session.close()


app_context = AppContext()
