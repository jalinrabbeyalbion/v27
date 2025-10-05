"""
Balance management views for the Albion Online Discord Bot.

This module provides UI components for managing user balances, including
confirmation dialogs for negative balances, balance resets, and leaderboard display.
"""

from typing import Callable, Dict, List, Optional, Tuple

import discord


class NegativeBalanceConfirmView(discord.ui.View):
    """
    Confirmation view for removing balance that results in negative balance.
    
    Provides Yes/No buttons to confirm or cancel balance removal when
    the operation would result in a negative balance for the user.
    
    Attributes:
        author_id: Discord ID of the user who initiated the command.
        member: Discord member whose balance is being modified.
        amount: Amount to be removed from the balance.
        guild: Discord guild where the operation is taking place.
        translation_func: Function to get translated strings.
        format_price_func: Function to format monetary values.
        remove_balance_func: Function to remove balance from a user.
        log_channel_id: Optional channel ID for logging balance changes.
    """
    
    def __init__(
        self,
        author_id: int,
        member: discord.Member,
        amount: int,
        guild: discord.Guild,
        translation_func: Callable[[str], str],
        format_price_func: Callable[[int], str],
        remove_balance_func: Callable[[int, int], None],
        log_channel_id: Optional[int] = None,
    ):
        """
        Initialize the negative balance confirmation view.
        
        Args:
            author_id: Discord ID of the command author.
            member: Member whose balance will be modified.
            amount: Amount to remove from balance.
            guild: Discord guild instance.
            translation_func: Function to get translated text.
            format_price_func: Function to format prices.
            remove_balance_func: Function to remove balance.
            log_channel_id: Optional logging channel ID.
        """
        super().__init__(timeout=60)
        self.author_id = author_id
        self.member = member
        self.amount = amount
        self.guild = guild
        self.translation_func = translation_func
        self.format_price_func = format_price_func
        self.remove_balance_func = remove_balance_func
        self.log_channel_id = log_channel_id

    @discord.ui.button(label="Sim", style=discord.ButtonStyle.danger)
    async def confirm(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Confirm button callback - removes balance even if it goes negative.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                self.translation_func("only_command_author_buttons"), ephemeral=True
            )
            return

        self.remove_balance_func(self.member.id, self.amount)
        await interaction.response.send_message(
            self.translation_func("remove_money_success").format(
                amount=self.format_price_func(self.amount), member=self.member.mention
            ),
            ephemeral=False,
        )

        if self.log_channel_id:
            canal = self.guild.get_channel(self.log_channel_id)
            if canal:
                await canal.send(
                    self.translation_func("log_message_remove_money").format(
                        author=interaction.user.mention,
                        amount=self.format_price_func(self.amount),
                        member=self.member.mention,
                    )
                )
        self.stop()

    @discord.ui.button(label="Não", style=discord.ButtonStyle.gray)
    async def cancel(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Cancel button callback - aborts the balance removal.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                self.translation_func("only_command_author_buttons"), ephemeral=True
            )
            return
        await interaction.response.send_message(
            self.translation_func("money_remove_cancelled"), ephemeral=True
        )
        self.stop()


class MoneyResetConfirmView(discord.ui.View):
    """
    Confirmation view for resetting all member balances.
    
    Provides Confirm/Cancel buttons for the irreversible operation
    of resetting all member balances to zero.
    
    Attributes:
        author_id: Discord ID of the user who initiated the command.
        guild: Discord guild where the reset is taking place.
        translation_func: Function to get translated strings.
        balances_dict: Reference to the balances dictionary.
        log_channel_id: Optional channel ID for logging the reset.
    """
    
    def __init__(
        self,
        author_id: int,
        guild: discord.Guild,
        translation_func: Callable[[str], str],
        balances_dict: Dict[int, int],
        log_channel_id: Optional[int] = None,
    ):
        """
        Initialize the money reset confirmation view.
        
        Args:
            author_id: Discord ID of the command author.
            guild: Discord guild instance.
            translation_func: Function to get translated text.
            balances_dict: Reference to the balances dictionary.
            log_channel_id: Optional logging channel ID.
        """
        super().__init__(timeout=60)
        self.author_id = author_id
        self.guild = guild
        self.translation_func = translation_func
        self.balances_dict = balances_dict
        self.log_channel_id = log_channel_id

    @discord.ui.button(label="Confirm Reset", style=discord.ButtonStyle.danger)
    async def confirm(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Confirm button callback - clears all balances.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                self.translation_func("only_command_author_buttons"), ephemeral=True
            )
            return

        member_count = len(self.balances_dict)
        self.balances_dict.clear()

        await interaction.response.send_message(
            self.translation_func("money_reset_success").format(count=member_count),
            ephemeral=False,
        )

        if self.log_channel_id:
            canal = self.guild.get_channel(self.log_channel_id)
            if canal:
                await canal.send(
                    self.translation_func("log_message_money_reset").format(
                        author=interaction.user.mention,
                        count=member_count,
                    )
                )
        self.stop()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.gray)
    async def cancel(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Cancel button callback - aborts the reset operation.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                self.translation_func("only_command_author_buttons"), ephemeral=True
            )
            return
        await interaction.response.send_message(
            self.translation_func("money_reset_cancelled"), ephemeral=True
        )
        self.stop()


class LeaderboardView(discord.ui.View):
    """
    Paginated leaderboard view for displaying member balances.
    
    Shows member balances in a paginated format with Previous/Next buttons,
    displaying positive and negative balances with proper formatting.
    
    Attributes:
        guild: Discord guild instance.
        all_balances: List of (user_id, balance) tuples sorted by balance.
        lang: Current language code.
        author_id: Discord ID of the user who requested the leaderboard.
        current_page: Current page number (0-indexed).
        items_per_page: Number of items to display per page.
        translation_func: Function to get translated strings.
        format_price_func: Function to format monetary values.
    """
    
    def __init__(
        self,
        guild: discord.Guild,
        all_balances: List[Tuple[int, int]],
        lang: str,
        author_id: int,
        translation_func: Callable[[str], str],
        format_price_func: Callable[[int], str],
    ):
        """
        Initialize the leaderboard view.
        
        Args:
            guild: Discord guild instance.
            all_balances: List of (user_id, balance) tuples.
            lang: Current language code.
            author_id: Discord ID who requested the leaderboard.
            translation_func: Function to get translated text.
            format_price_func: Function to format prices.
        """
        super().__init__(timeout=180)
        self.guild = guild
        self.all_balances = all_balances
        self.lang = lang
        self.author_id = author_id
        self.current_page = 0
        self.items_per_page = 20
        self.translation_func = translation_func
        self.format_price_func = format_price_func

        self.update_buttons()

    def update_buttons(self) -> None:
        """Update button states based on current page."""
        self.clear_items()

        total_pages = max(1, (len(self.all_balances) - 1) // self.items_per_page + 1)

        if total_pages > 1:
            prev_button = discord.ui.Button(
                label="◀️ " + self.translation_func("button_previous"),
                style=discord.ButtonStyle.gray,
                disabled=(self.current_page == 0),
            )
            prev_button.callback = self.previous_page
            self.add_item(prev_button)

            next_button = discord.ui.Button(
                label=self.translation_func("button_next") + " ▶️",
                style=discord.ButtonStyle.gray,
                disabled=(self.current_page >= total_pages - 1),
            )
            next_button.callback = self.next_page
            self.add_item(next_button)

    def create_embed(self) -> discord.Embed:
        """
        Create the leaderboard embed for the current page.
        
        Returns:
            Discord Embed object with formatted leaderboard data.
        """
        start_idx = self.current_page * self.items_per_page
        end_idx = start_idx + self.items_per_page
        page_balances = self.all_balances[start_idx:end_idx]

        embed = discord.Embed(
            title="🏆 " + self.translation_func("leaderboard_title"),
            description=self.translation_func("leaderboard_positive_description"),
            color=discord.Color.gold(),
        )

        saldos_formatados = [
            self.format_price_func(abs(saldo)) for _, saldo in page_balances
        ]
        max_len = max(len(s) for s in saldos_formatados) if saldos_formatados else 0

        linhas = []
        for idx, ((user_id, saldo), saldo_fmt) in enumerate(
            zip(page_balances, saldos_formatados, strict=False), start=start_idx + 1
        ):
            user = self.guild.get_member(user_id)
            mention = user.mention if user else f"<@{user_id}>"
            saldo_fmt_alinhado = saldo_fmt.rjust(max_len, " ")

            medal = ""
            if idx == 1:
                medal = "🥇 "
            elif idx == 2:
                medal = "🥈 "
            elif idx == 3:
                medal = "🥉 "

            if saldo >= 0:
                linhas.append(f"{medal}**{idx}.** {mention} — 💰 `{saldo_fmt_alinhado}`")
            else:
                linhas.append(f"{medal}**{idx}.** {mention} — ⚠️ `-{saldo_fmt_alinhado}`")

        embed.description = (
            "\n".join(linhas) if linhas else self.translation_func("no_balances")
        )

        total_to_pay = sum(saldo for _, saldo in self.all_balances if saldo > 0)
        total_to_receive = sum(abs(saldo) for _, saldo in self.all_balances if saldo < 0)

        embed.add_field(
            name=self.translation_func("total_to_pay_label"),
            value=f"**{self.format_price_func(total_to_pay)}**",
            inline=True,
        )

        embed.add_field(
            name=self.translation_func("total_to_receive_label"),
            value=f"**{self.format_price_func(total_to_receive)}**",
            inline=True,
        )

        total_pages = max(1, (len(self.all_balances) - 1) // self.items_per_page + 1)
        if total_pages > 1:
            embed.set_footer(
                text=self.translation_func("page_footer").format(
                    current=self.current_page + 1, total=total_pages
                )
            )

        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """
        Check if interaction is allowed (always True for leaderboard).
        
        Args:
            interaction: Discord interaction object.
            
        Returns:
            Always returns True.
        """
        return True

    async def previous_page(self, interaction: discord.Interaction) -> None:
        """
        Navigate to the previous page.
        
        Args:
            interaction: Discord interaction object.
        """
        self.current_page = max(0, self.current_page - 1)
        self.update_buttons()
        await interaction.response.edit_message(embed=self.create_embed(), view=self)

    async def next_page(self, interaction: discord.Interaction) -> None:
        """
        Navigate to the next page.
        
        Args:
            interaction: Discord interaction object.
        """
        total_pages = max(1, (len(self.all_balances) - 1) // self.items_per_page + 1)
        self.current_page = min(total_pages - 1, self.current_page + 1)
        self.update_buttons()
        await interaction.response.edit_message(embed=self.create_embed(), view=self)
