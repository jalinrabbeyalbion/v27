"""
Balance management commands for the Albion Online Discord Bot.

This module provides commands for checking, adding, removing, and resetting user balances.
"""

import logging
from typing import Callable, Optional

import discord
from discord import app_commands
from discord.ext import commands

from ..views.balance_views import (
    LeaderboardView,
    MoneyResetConfirmView,
    NegativeBalanceConfirmView,
)

logger = logging.getLogger(__name__)


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register balance commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - balance_service: Balance service instance
                - translation_func: Callable[[str], str] - Translation function
                - format_price_func: Callable[[int], str] - Price formatting function
                - log_channel_id_getter: Callable[[], Optional[int]] - Get log channel ID
    """
    balance_service = services["balance_service"]
    translation_func = services["translation_func"]
    format_price_func = services["format_price_func"]
    log_channel_id_getter = services["log_channel_id_getter"]
    log_channel_id_setter = services.get("log_channel_id_setter")
    
    @bot.tree.command(
        name="balance-check",
        description="Mostra o saldo de um membro específico ou de quem executou o comando",
    )
    async def balance_check(
        interaction: discord.Interaction, membro: Optional[discord.Member] = None
    ) -> None:
        """
        Check balance of a member or yourself.
        
        Args:
            interaction: Discord interaction object.
            membro: Optional member to check balance for. Defaults to command author.
        """
        try:
            if membro is None:
                membro = interaction.user
            saldo = balance_service.get_balance(membro.id)

            balance_channel = discord.utils.get(
                interaction.guild.text_channels, name="📊-balance-checker"
            )
            if not balance_channel:
                balance_channel = discord.utils.get(
                    interaction.guild.text_channels, name="balance-checker"
                )
            if not balance_channel:
                balance_channel = discord.utils.get(interaction.guild.text_channels, name="balance")

            message_content = translation_func("balance_of_user").format(
                member=membro.mention, amount=format_price_func(saldo)
            )

            if balance_channel:
                await balance_channel.send(message_content)
                await interaction.response.send_message(
                    translation_func("message_sent_to_balance"), ephemeral=True
                )
            else:
                await interaction.response.send_message(message_content, ephemeral=False)
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in balance-check: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(
                    "❌ Bot does not have permission to send messages in balance channel", 
                    ephemeral=True
                )
        except Exception as e:
            logger.exception(f"❌ Unexpected error in balance-check command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @bot.tree.command(name="balance-add", description="Adiciona saldo para um membro específico")
    async def balance_add(
        interaction: discord.Interaction, membro: discord.Member, valor: int
    ) -> None:
        """
        Add balance to a member.
        
        Args:
            interaction: Discord interaction object.
            membro: Member to add balance to.
            valor: Amount to add.
        """
        try:
            if not (
                interaction.user.guild_permissions.administrator
                or discord.utils.get(interaction.user.roles, name="Manager O Rebanho")
            ):
                await interaction.response.send_message(
                    translation_func("no_permission"), ephemeral=True
                )
                return

            balance_service.add_balance(membro.id, valor)
            await interaction.response.send_message(
                translation_func("add_money_success").format(
                    amount=format_price_func(valor), member=membro.mention
                ),
                ephemeral=False,
            )

            log_channel_id = log_channel_id_getter()
            if log_channel_id:
                canal = interaction.guild.get_channel(log_channel_id)
                if canal:
                    await canal.send(
                        translation_func("log_message_add_money").format(
                            author=interaction.user.mention,
                            amount=format_price_func(valor),
                            member=membro.mention,
                        )
                    )
        except Exception as e:
            logger.error(f"❌ Error in balance-add command: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
            else:
                await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)

    @bot.tree.command(name="balance-remove", description="Remove saldo de um membro específico")
    async def balance_remove(
        interaction: discord.Interaction, membro: discord.Member, valor: int
    ) -> None:
        """
        Remove balance from a member.
        
        Args:
            interaction: Discord interaction object.
            membro: Member to remove balance from.
            valor: Amount to remove.
        """
        try:
            if not (
                interaction.user.guild_permissions.administrator
                or discord.utils.get(interaction.user.roles, name="Manager O Rebanho")
            ):
                await interaction.response.send_message(
                    translation_func("no_permission"), ephemeral=True
                )
                return

            current_balance = balance_service.get_balance(membro.id)
            new_balance = current_balance - valor

            if new_balance < 0:
                log_channel_id = log_channel_id_getter()
                view = NegativeBalanceConfirmView(
                    interaction.user.id,
                    membro,
                    valor,
                    interaction.guild,
                    translation_func,
                    format_price_func,
                    balance_service.remove_balance,
                    log_channel_id,
                )
                await interaction.response.send_message(
                    translation_func("money_remove_negative_warning").format(
                        member=membro.mention,
                        current=format_price_func(current_balance),
                        new=format_price_func(new_balance),
                    ),
                    view=view,
                    ephemeral=True,
                )
                return

            balance_service.remove_balance(membro.id, valor)
            await interaction.response.send_message(
                translation_func("remove_money_success").format(
                    amount=format_price_func(valor), member=membro.mention
                ),
                ephemeral=False,
            )

            log_channel_id = log_channel_id_getter()
            if log_channel_id:
                canal = interaction.guild.get_channel(log_channel_id)
                if canal:
                    await canal.send(
                        translation_func("log_message_remove_money").format(
                            author=interaction.user.mention,
                            amount=format_price_func(valor),
                            member=membro.mention,
                        )
                    )
        except Exception as e:
            logger.error(f"❌ Error in balance-remove command: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
            else:
                await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)

    @bot.tree.command(
        name="balance-reset",
        description="Reset all member balances to zero (Owner only - IRREVERSIBLE)",
    )
    async def balance_reset(interaction: discord.Interaction) -> None:
        """
        Reset all balances to zero. Owner only.
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            if interaction.user.id != interaction.guild.owner_id:
                await interaction.response.send_message(
                    translation_func("only_owner_permission"), ephemeral=True
                )
                return

            all_balances = balance_service.get_all_balances()
            member_count = len(all_balances)
            
            log_channel_id = log_channel_id_getter()
            view = MoneyResetConfirmView(
                author_id=interaction.user.id,
                guild=interaction.guild,
                translation_func=translation_func,
                format_price_func=format_price_func,
                reset_func=balance_service.reset_all,
                log_channel_id=log_channel_id,
            )
            await interaction.response.send_message(
                translation_func("money_reset_warning").format(count=member_count),
                view=view,
                ephemeral=True,
            )
        except Exception as e:
            logger.error(f"❌ Error in balance-reset command: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
            else:
                await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)

    @bot.tree.command(
        name="set-log-money", description="Define o canal de log para comandos de dinheiro"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def set_log_money(interaction: discord.Interaction, canal: discord.TextChannel) -> None:
        """
        Set the log channel for money commands.
        
        Args:
            interaction: Discord interaction object.
            canal: Channel to use for logging.
        """
        try:
            if log_channel_id_setter:
                log_channel_id_setter(canal.id)
            await interaction.response.send_message(
                translation_func("set_log_money_confirm").format(channel=canal.mention),
                ephemeral=True,
            )
        except Exception as e:
            logger.error(f"❌ Error in set-log-money command: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
            else:
                await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)

    @bot.tree.command(name="lb", description="Mostra o ranking de todos os membros com saldo")
    async def lb(interaction: discord.Interaction) -> None:
        """
        Show balance leaderboard with pagination.
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            all_balances = balance_service.get_leaderboard()

            if not all_balances:
                await interaction.response.send_message(
                    translation_func("no_balances"), ephemeral=True
                )
                return

            current_language = services.get("current_language", "EN-US")
            view = LeaderboardView(
                guild=interaction.guild,
                all_balances=all_balances,
                lang=current_language,
                author_id=interaction.user.id,
                translation_func=translation_func,
                format_price_func=format_price_func,
            )

            embed = view.create_embed()
            await interaction.response.send_message(embed=embed, view=view, ephemeral=False)
        except Exception as e:
            logger.error(f"❌ Error in lb command: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(f"❌ Erro: {e}", ephemeral=True)
            else:
                await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)
