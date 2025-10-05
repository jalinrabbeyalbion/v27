"""
Text and number formatting utilities
"""

import unicodedata


def format_price(value: float) -> str:
    """
    Format price value with thousands separator

    Args:
        value: Price value to format

    Returns:
        Formatted price string
    """
    return f"{int(round(value)):,}".replace(",", ".")


def normalize_text(text: str) -> str:
    """
    Normalize text for comparison (case-insensitive, unicode normalized)

    Args:
        text: Text to normalize

    Returns:
        Normalized text
    """
    if not isinstance(text, str):
        return ""
    return unicodedata.normalize("NFKC", text).casefold().strip()


def generate_equivalent_ids(base_id: str) -> list[str]:
    """
    Generate equivalent item IDs based on total power (tier + enchantment)
    Example: T4.1 and T5.0 have the same total power (5), so they are equivalent

    Args:
        base_id: Item ID in format "T4_ITEM@1"

    Returns:
        List of equivalent IDs with same total power
    """
    if "@" not in base_id:
        base_id += "@0"

    id_main, enchant_str = base_id.split("@")
    tier_str, *rest = id_main.split("_")

    if not tier_str.startswith("T"):
        return [base_id]

    try:
        tier = int(tier_str[1])
        enchant = int(enchant_str)
    except ValueError:
        return [base_id]

    equivalents = []
    total_power = tier + enchant

    for t in range(4, 9):
        e = total_power - t
        if 0 <= e <= 4:
            new_id = f"T{t}_{'_'.join(rest)}@{e}"
            equivalents.append(new_id)

    return equivalents
