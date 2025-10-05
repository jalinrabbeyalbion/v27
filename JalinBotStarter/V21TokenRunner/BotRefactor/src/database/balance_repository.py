"""
Balance repository for managing user balance persistence.
"""

from typing import Dict

from .json_storage import JSONStorage


class BalanceRepository:
    """
    Repository for managing user balance data persistence using JSON storage.
    
    Provides methods to get, add, remove, and reset user balances while
    abstracting the underlying JSON storage mechanism.
    
    Attributes:
        storage: JSONStorage instance for persistence
        _balances: In-memory cache of user balances
    """

    def __init__(self, storage: JSONStorage):
        """
        Initialize the balance repository.
        
        Args:
            storage: JSONStorage instance for data persistence
        """
        self.storage = storage
        self._balances: Dict[int, int] = {}
        self.load_balances()

    def get_balance(self, user_id: int) -> int:
        """
        Get the balance for a specific user.
        
        Args:
            user_id: Discord user ID
            
        Returns:
            User's current balance, or 0 if not found
        """
        return self._balances.get(user_id, 0)

    def add_balance(self, user_id: int, amount: int) -> None:
        """
        Add balance to a user's account.
        
        Args:
            user_id: Discord user ID
            amount: Amount to add (can be negative to subtract)
        """
        current = self._balances.get(user_id, 0)
        self._balances[user_id] = current + amount
        self.save_balances()

    def remove_balance(self, user_id: int, amount: int) -> None:
        """
        Remove balance from a user's account.
        
        Args:
            user_id: Discord user ID
            amount: Amount to remove
        """
        current = self._balances.get(user_id, 0)
        self._balances[user_id] = current - amount
        self.save_balances()

    def reset_all_balances(self) -> int:
        """
        Reset all user balances to zero.
        
        Returns:
            Number of users whose balances were reset
        """
        member_count = len(self._balances)
        self._balances = {}
        self.save_balances()
        return member_count

    def get_all_balances(self) -> Dict[int, int]:
        """
        Get all user balances.
        
        Returns:
            Dictionary mapping user IDs to their balances
        """
        return self._balances.copy()

    def load_balances(self) -> None:
        """
        Load balance data from JSON storage.
        
        Converts string keys from JSON to integer user IDs.
        """
        data = self.storage.load_balance_data()
        self._balances = {int(uid): balance for uid, balance in data.items()}

    def save_balances(self) -> None:
        """
        Save balance data to JSON storage.
        
        Converts integer user IDs to strings for JSON compatibility.
        """
        data = {str(uid): balance for uid, balance in self._balances.items()}
        self.storage.save_balance_data(data)
