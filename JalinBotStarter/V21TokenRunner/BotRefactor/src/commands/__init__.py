"""
Discord command handlers for the Albion Online bot.

This module provides organized command registration functions for all bot commands.
Each sub-module contains related commands grouped by functionality.
"""

from .balance import register_commands as register_balance_commands
from .cta import register_commands as register_cta_commands
from .docs import register_commands as register_docs_commands
from .language import register_commands as register_language_commands
from .market import register_commands as register_market_commands
from .multa import register_commands as register_multa_commands
from .regear import register_commands as register_regear_commands
from .setup import register_commands as register_setup_commands

__all__ = [
    "register_language_commands",
    "register_balance_commands",
    "register_market_commands",
    "register_regear_commands",
    "register_cta_commands",
    "register_multa_commands",
    "register_setup_commands",
    "register_docs_commands",
]
