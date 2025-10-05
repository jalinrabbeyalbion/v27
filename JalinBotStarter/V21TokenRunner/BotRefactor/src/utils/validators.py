"""
Input validation and permission checking utilities.

This module provides functions for validating user permissions and processing
user input for the Albion Online bot.
"""

import json
import logging
from typing import Optional

import discord

logger = logging.getLogger(__name__)


# ---------------- MULTA PERMISSIONS ----------------
MULTA_PERMISSIONS_FILE = "multa_permissions.json"


def load_multa_permissions() -> dict:
    """
    Load multa permissions from JSON file.

    Returns:
        Dictionary containing 'members' and 'roles' lists with IDs of users/roles
        who have permission to use multa commands. Returns default empty structure
        if file doesn't exist or on error.

    Example:
        >>> perms = load_multa_permissions()
        >>> perms
        {'members': [123456789], 'roles': [987654321]}
    """
    try:
        with open(MULTA_PERMISSIONS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"members": [], "roles": []}
    except Exception as e:
        logger.error(f"❌ Error loading multa permissions: {e}")
        return {"members": [], "roles": []}


def save_multa_permissions(data: dict) -> None:
    """
    Save multa permissions to JSON file.

    Args:
        data: Dictionary containing 'members' and 'roles' lists with IDs.

    Example:
        >>> save_multa_permissions({'members': [123], 'roles': [456]})
    """
    try:
        with open(MULTA_PERMISSIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        logger.error(f"❌ Error saving multa permissions: {e}")


def has_multa_permission(user: discord.Member) -> bool:
    """
    Check if a user has permission to use multa commands.

    This function checks multiple permission sources in order:
    1. Server administrator permission
    2. "Manager O Rebanho" role
    3. User ID in permissions file
    4. Any user role ID in permissions file

    Args:
        user: Discord member to check permissions for.

    Returns:
        True if user has multa permission, False otherwise.

    Example:
        >>> member = guild.get_member(123456789)
        >>> if has_multa_permission(member):
        ...     await apply_multa(member)
    """
    if user.guild_permissions.administrator:
        return True

    if discord.utils.get(user.roles, name="Manager O Rebanho"):
        return True

    perms = load_multa_permissions()

    if user.id in perms.get("members", []):
        return True

    for role in user.roles:
        if role.id in perms.get("roles", []):
            return True

    return False


# ---------------- INPUT VALIDATION ----------------


def validate_item_input(user_input: str) -> tuple[Optional[str], int]:
    """
    Validate and parse user item input.

    Extracts tier, enchantment, and quantity from user input strings.
    Supports formats like: "sword", "sword 5.1", "iron ore 10"

    Args:
        user_input: Raw text input from user.

    Returns:
        Tuple of (parsed_name, quantity) where parsed_name is the item name
        without tier/enchantment/quantity, and quantity is the amount requested.
        Returns (None, 1) if input is invalid.

    Example:
        >>> validate_item_input("iron ore 5.1 10")
        ('iron ore', 10)
        >>> validate_item_input("invalid")
        (None, 1)
    """
    try:
        parts = user_input.strip().split()
        if not parts:
            return None, 1

        qtd = 1
        if parts[-1].isdigit():
            qtd = int(parts[-1])
            parts = parts[:-1]

        if parts and "." in parts[-1]:
            parts = parts[:-1]

        name_input = " ".join(parts).strip()
        return name_input if name_input else None, qtd
    except Exception:
        return None, 1


def parse_tier_enchant(tier_enchant_str: str) -> tuple[int, int]:
    """
    Parse tier and enchantment from string format "5.1".

    Args:
        tier_enchant_str: String in format "tier.enchant" (e.g., "5.1", "4.0").

    Returns:
        Tuple of (tier, enchantment) as integers. Returns (4, 0) as default
        if parsing fails.

    Example:
        >>> parse_tier_enchant("5.1")
        (5, 1)
        >>> parse_tier_enchant("8.3")
        (8, 3)
        >>> parse_tier_enchant("invalid")
        (4, 0)
    """
    try:
        if "." not in tier_enchant_str:
            return 4, 0

        tier_str, enchant_str = tier_enchant_str.split(".")
        tier = int(tier_str)
        enchant = int(enchant_str)

        if 4 <= tier <= 8 and 0 <= enchant <= 4:
            return tier, enchant

        return 4, 0
    except (ValueError, AttributeError):
        return 4, 0


def validate_quantity(quantity_str: str, max_quantity: int = 1000) -> Optional[int]:
    """
    Validate quantity string and ensure it's within acceptable range.

    Args:
        quantity_str: String representation of quantity.
        max_quantity: Maximum allowed quantity (default: 1000).

    Returns:
        Validated quantity as integer, or None if invalid.

    Example:
        >>> validate_quantity("10")
        10
        >>> validate_quantity("5000", max_quantity=100)
        None
        >>> validate_quantity("abc")
        None
    """
    try:
        qty = int(quantity_str)
        if 1 <= qty <= max_quantity:
            return qty
        return None
    except (ValueError, TypeError):
        return None
