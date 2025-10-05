"""
Tests for Balance Service
"""

import pytest
from unittest.mock import Mock, patch
from src.services.balance_service import BalanceService
from src.database.json_storage import JSONStorage


@pytest.fixture
def mock_storage():
    """Create a mock JSONStorage instance"""
    storage = Mock(spec=JSONStorage)
    storage.load_balance_data.return_value = {"123": 1000, "456": -500}
    storage.save_balance_data.return_value = True
    return storage


@pytest.fixture
def balance_service(mock_storage):
    """Create a BalanceService instance with mock storage"""
    return BalanceService(mock_storage)


def test_get_balance_existing_user(balance_service):
    """Test getting balance for existing user"""
    balance = balance_service.get_balance(123)
    assert balance == 1000


def test_get_balance_nonexistent_user(balance_service):
    """Test getting balance for user that doesn't exist"""
    balance = balance_service.get_balance(999)
    assert balance == 0


def test_add_balance(balance_service, mock_storage):
    """Test adding balance to user"""
    new_balance = balance_service.add_balance(123, 500)
    assert new_balance == 1500
    mock_storage.save_balance_data.assert_called_once()


def test_remove_balance(balance_service, mock_storage):
    """Test removing balance from user"""
    new_balance = balance_service.remove_balance(123, 300)
    assert new_balance == 700
    mock_storage.save_balance_data.assert_called_once()


def test_set_balance(balance_service, mock_storage):
    """Test setting user balance to specific amount"""
    new_balance = balance_service.set_balance(123, 2000)
    assert new_balance == 2000
    mock_storage.save_balance_data.assert_called_once()


def test_reset_all_balances(balance_service, mock_storage):
    """Test resetting all balances"""
    balance_service.reset_all()
    assert balance_service.balance_data == {}
    mock_storage.save_balance_data.assert_called_once()


def test_get_leaderboard(balance_service):
    """Test getting sorted leaderboard"""
    leaderboard = balance_service.get_leaderboard()
    assert len(leaderboard) == 2
    assert leaderboard[0] == (123, 1000)  # Highest first
    assert leaderboard[1] == (456, -500)


def test_negative_balance_allowed(balance_service):
    """Test that negative balances are allowed"""
    new_balance = balance_service.remove_balance(123, 2000)
    assert new_balance == -1000
