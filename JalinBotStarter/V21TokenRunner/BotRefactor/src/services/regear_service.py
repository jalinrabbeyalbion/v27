"""
Regear service for managing regear payment processing.
"""

from typing import Callable, List, Optional, Tuple

import discord

from ..database.balance_repository import BalanceRepository


class RegearService:
    """
    Service for managing regear payment processing.
    
    Handles the business logic for regear payments, including parsing item inputs,
    calculating total costs, and depositing amounts to user balances.
    
    Attributes:
        balance_repository: Repository for balance operations
        translation_func: Function to get translated strings
        format_price_func: Function to format monetary values
    """
    
    def __init__(
        self,
        balance_repository: BalanceRepository,
        translation_func: Callable[[str], str],
        format_price_func: Callable[[int], str],
    ):
        """
        Initialize the regear service.
        
        Args:
            balance_repository: Repository for managing user balances
            translation_func: Function to get translated text
            format_price_func: Function to format prices
        """
        self.balance_repository = balance_repository
        self.translation_func = translation_func
        self.format_price_func = format_price_func
    
    def process_regear_payment(
        self,
        user_id: int,
        amount: int,
    ) -> int:
        """
        Process a regear payment by adding balance to a user.
        
        Args:
            user_id: Discord user ID to receive payment
            amount: Amount to add to balance
            
        Returns:
            New balance after payment
        """
        self.balance_repository.add_balance(user_id, amount)
        return self.balance_repository.get_balance(user_id)
    
    def parse_item_input(
        self,
        user_input: str,
        parse_input_func: Callable[[str], Tuple[Optional[str], Optional[str], int]],
    ) -> Tuple[Optional[str], Optional[str], int]:
        """
        Parse user item input into item ID, language, and quantity.
        
        Args:
            user_input: Raw text input from user
            parse_input_func: Function to parse the input
            
        Returns:
            Tuple of (item_id, language_code, quantity)
        """
        return parse_input_func(user_input)
    
    def parse_items_list(
        self,
        items_text: str,
        parse_input_func: Callable[[str], Tuple[Optional[str], Optional[str], int]],
    ) -> List[Tuple[Optional[str], Optional[str], int]]:
        """
        Parse a comma-separated list of items.
        
        Args:
            items_text: Comma-separated item text
            parse_input_func: Function to parse individual items
            
        Returns:
            List of parsed items as (item_id, language_code, quantity) tuples
        """
        items = []
        lines = items_text.split(",")
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            item_id, lang_code, qtd = parse_input_func(line)
            if item_id:
                items.append((item_id, lang_code, qtd))
        
        return items
    
    def calculate_total_cost(
        self,
        price_results: List[Tuple],
    ) -> int:
        """
        Calculate total cost from price results.
        
        Args:
            price_results: List of price result tuples containing price and quantity
            
        Returns:
            Total sum of all item costs
        """
        total = 0
        for result in price_results:
            # Result format: (tier_enchant, name, quality, city, price, used_id, quality_number, qtd, icon)
            if len(result) >= 9:
                price = result[4]
                qtd = result[7]
                total += price * qtd
        
        return int(total)
    
    def get_regear_summary(
        self,
        member: discord.Member,
        total_amount: int,
    ) -> str:
        """
        Generate a regear payment summary message.
        
        Args:
            member: Discord member receiving payment
            total_amount: Total amount being paid
            
        Returns:
            Formatted summary message
        """
        return self.translation_func("regear_summary").format(
            member=member.mention,
            amount=self.format_price_func(total_amount)
        )
