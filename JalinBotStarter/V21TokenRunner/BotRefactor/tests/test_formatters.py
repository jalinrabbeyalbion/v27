"""
Tests for formatting utilities
"""

import pytest
from src.utils.formatters import format_price, normalize_text, generate_equivalent_ids


def test_format_price_basic():
    """Test basic price formatting"""
    assert format_price(1000) == "1.000"
    assert format_price(1000000) == "1.000.000"
    assert format_price(500) == "500"


def test_format_price_with_decimals():
    """Test price formatting with decimal values"""
    assert format_price(1234.56) == "1.235"  # Rounded
    assert format_price(999.4) == "999"


def test_normalize_text_basic():
    """Test basic text normalization"""
    assert normalize_text("Hello World") == "hello world"
    assert normalize_text("UPPERCASE") == "uppercase"
    assert normalize_text("  spaces  ") == "spaces"


def test_normalize_text_unicode():
    """Test unicode normalization"""
    assert normalize_text("café") == "café"
    assert normalize_text("naïve") == "naïve"


def test_normalize_text_empty():
    """Test normalization of empty/invalid input"""
    assert normalize_text("") == ""
    assert normalize_text(None) == ""
    assert normalize_text(123) == ""


def test_generate_equivalent_ids_basic():
    """Test generating equivalent IDs"""
    equivalents = generate_equivalent_ids("T4_SWORD@1")
    
    # T4.1 has total power 5, so equivalents are T4.1 and T5.0
    assert "T4_SWORD@1" in equivalents
    assert "T5_SWORD@0" in equivalents
    assert len(equivalents) == 2


def test_generate_equivalent_ids_no_enchant():
    """Test equivalent IDs for item without enchantment"""
    equivalents = generate_equivalent_ids("T6_HELMET")
    
    # Should add @0 and generate equivalents for power 6
    assert "T6_HELMET@0" in equivalents
    assert "T5_HELMET@1" in equivalents
    assert "T4_HELMET@2" in equivalents


def test_generate_equivalent_ids_max_enchant():
    """Test equivalent IDs with maximum enchantment"""
    equivalents = generate_equivalent_ids("T8_BOOTS@4")
    
    # T8.4 has total power 12, only T8.4 is valid (others exceed tier limits)
    assert "T8_BOOTS@4" in equivalents


def test_generate_equivalent_ids_invalid():
    """Test handling of invalid item IDs"""
    equivalents = generate_equivalent_ids("INVALID_ID")
    assert equivalents == ["INVALID_ID"]
    
    equivalents = generate_equivalent_ids("NOT_A_TIER")
    assert equivalents == ["NOT_A_TIER"]
