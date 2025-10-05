"""
Balance management service - delegates to BalanceRepository for persistence.
"""

from typing import Dict, List, Tuple
from ..database.balance_repository import BalanceRepository


class BalanceService:
    """
    Manages user balance operations by delegating to BalanceRepository.
    
    This service provides a high-level API for balance operations and ensures
    all balance data is managed through a single source of truth (BalanceRepository).
    """

    def __init__(self, balance_repository: BalanceRepository):
        """
        Initialize BalanceService with a repository.
        
        Args:
            balance_repository: Repository for balance persistence
        """
        self.balance_repository = balance_repository

    def get_balance(self, user_id: int) -> int:
        """
        Get balance for a user.
        
        Args:
            user_id: Discord user ID
            
        Returns:
            User's current balance
        """
        return self.balance_repository.get_balance(user_id)

    def add_balance(self, user_id: int, amount: int) -> int:
        """
        Add balance to a user.
        
        Args:
            user_id: Discord user ID
            amount: Amount to add
            
        Returns:
            User's new balance after addition
        """
        self.balance_repository.add_balance(user_id, amount)
        return self.balance_repository.get_balance(user_id)

    def remove_balance(self, user_id: int, amount: int) -> int:
        """
        Remove balance from a user.
        
        Args:
            user_id: Discord user ID
            amount: Amount to remove
            
        Returns:
            User's new balance after removal
        """
        self.balance_repository.remove_balance(user_id, amount)
        return self.balance_repository.get_balance(user_id)

    def set_balance(self, user_id: int, amount: int) -> int:
        """
        Set balance for a user.
        
        Args:
            user_id: Discord user ID
            amount: New balance amount
            
        Returns:
            User's new balance
        """
        current = self.balance_repository.get_balance(user_id)
        difference = amount - current
        if difference > 0:
            self.balance_repository.add_balance(user_id, difference)
        elif difference < 0:
            self.balance_repository.remove_balance(user_id, abs(difference))
        return self.balance_repository.get_balance(user_id)

    def reset_all(self) -> int:
        """
        Reset all balances to zero.
        
        Returns:
            Number of users whose balances were reset
        """
        return self.balance_repository.reset_all_balances()

    def get_all_balances(self) -> Dict[int, int]:
        """
        Get all user balances.
        
        Returns:
            Dictionary mapping user IDs to balances
        """
        return self.balance_repository.get_all_balances()

    def get_leaderboard(self) -> List[Tuple[int, int]]:
        """
        Get sorted leaderboard of balances.
        
        Returns:
            List of (user_id, balance) tuples sorted by balance (highest first)
        """
        balances = self.balance_repository.get_all_balances()
        return sorted(
            balances.items(),
            key=lambda x: x[1],
            reverse=True,
        )
