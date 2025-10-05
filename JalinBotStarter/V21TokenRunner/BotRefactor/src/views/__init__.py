"""
Views package for the Albion Online Discord Bot.

This package contains all Discord UI components including Views, Modals,
and Select menus organized by functionality.
"""

from .balance_views import (
    LeaderboardView,
    MoneyResetConfirmView,
    NegativeBalanceConfirmView,
)
from .docs_views import HowToUseLanguageSelect, HowToUseLanguageView
from .language_views import LanguageSelect, LanguageView
from .regear_views import DepositConfirmView, ItemsModal
from .role_views import RoleSelectionView
from .setup_views import BotDeleteConfirmView, BotInstallConfirmView

__all__ = [
    "LanguageSelect",
    "LanguageView",
    "NegativeBalanceConfirmView",
    "MoneyResetConfirmView",
    "LeaderboardView",
    "ItemsModal",
    "DepositConfirmView",
    "BotInstallConfirmView",
    "BotDeleteConfirmView",
    "RoleSelectionView",
    "HowToUseLanguageSelect",
    "HowToUseLanguageView",
]
