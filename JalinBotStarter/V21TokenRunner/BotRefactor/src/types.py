"""
Type definitions e TypedDicts para melhorar type safety e autocomplete.
"""

from typing import TypedDict, Callable, Any, Optional
from discord.ext import commands


class ServicesDict(TypedDict, total=False):
    """Type definition para dicionário de services do bot."""
    balance_service: Any
    multa_service: Any
    regear_service: Any
    cta_service: Any
    role_service: Any
    albion_api: Any
    autocomplete_manager: Any
    balance_repo: Any
    multa_repo: Any
    role_repo: Any
    lang_options: list[tuple[str, str]]
    translation_func: Callable[[str], str]
    set_language_func: Callable[[str], None]
    format_price_func: Callable[[int], str]
    log_channel_id_getter: Callable[[], Optional[int]]
    log_channel_id_setter: Callable[[int], None]
    current_language: str
    get_current_language: Callable[[], str]
    parse_input_func: Callable
    generate_ids_func: Callable
    get_item_name_func: Callable
    create_image_func: Callable
    quality_autocomplete_func: Callable
    get_sell_orders_func: Callable
    fetch_icon_func: Callable
    translator: Any
    auto_setup_role_selection: Callable


class PriceData(TypedDict):
    """Type definition para dados de preço."""
    city: str
    quality: str
    price: int
    item_id: str
    quality_num: int


class CacheStats(TypedDict):
    """Type definition para estatísticas de cache."""
    price_cache_size: int
    item_cache_size: int
    icon_cache_size: int


class RateLimiterStats(TypedDict):
    """Type definition para estatísticas de rate limiter."""
    recent_requests: int
    max_requests: int
    time_window: int
    usage_percent: float
