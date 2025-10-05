"""
Regear payment views for the Albion Online Discord Bot.

This module provides UI components for processing regear payments,
including item collection modal and deposit confirmation dialogs.
"""

import asyncio
import logging
from io import BytesIO
from typing import Any, Callable, Dict, List, Optional, Tuple

import aiohttp
import discord

logger = logging.getLogger(__name__)


class ItemsModal(discord.ui.Modal, title="Informe os itens"):
    """
    Modal dialog for collecting regear items from the user.
    
    Provides a text input field where users can enter comma-separated items
    for regear payment calculation. The modal processes the items, fetches
    prices, generates an image, and shows a deposit confirmation.
    
    Attributes:
        items_input: Text input field for item entry.
        target_member: Discord member who will receive the regear payment.
        author_id: Discord ID of the user initiating the payment.
        translation_func: Function to get translated strings.
        parse_input_func: Function to parse user input into item data.
        get_sell_orders_func: Function to fetch sell orders from API.
        generate_ids_func: Function to generate equivalent item IDs.
        get_item_name_func: Function to get item name by ID.
        fetch_icon_func: Function to fetch item icon.
        create_image_func: Function to create price table image.
        format_price_func: Function to format monetary values.
        current_language: Current bot language code.
    """
    
    items_input = discord.ui.TextInput(
        label="Itens (separados por vírgula)",
        style=discord.TextStyle.paragraph,
        placeholder="Ex: sword 5.1, t5 helmet, iron ore 10",
        required=True,
        max_length=1000,
    )

    def __init__(
        self,
        target_member: discord.Member,
        author_id: int,
        translation_func: Callable[[str], str],
        parse_input_func: Callable[[str], Tuple[Optional[str], Optional[str], int]],
        get_sell_orders_func: Callable,
        generate_ids_func: Callable[[str], List[str]],
        get_item_name_func: Callable[[str, str], str],
        fetch_icon_func: Callable,
        create_image_func: Callable,
        format_price_func: Callable[[int], str],
        current_language: str,
    ):
        """
        Initialize the items collection modal.
        
        Args:
            target_member: Member who will receive the payment.
            author_id: Discord ID of the command author.
            translation_func: Function to get translated text.
            parse_input_func: Function to parse item input.
            get_sell_orders_func: Function to fetch sell orders.
            generate_ids_func: Function to generate equivalent IDs.
            get_item_name_func: Function to get item names.
            fetch_icon_func: Function to fetch item icons.
            create_image_func: Function to create price image.
            format_price_func: Function to format prices.
            current_language: Current language code.
        """
        super().__init__()
        self.target_member = target_member
        self.author_id = author_id
        self.translation_func = translation_func
        self.parse_input_func = parse_input_func
        self.get_sell_orders_func = get_sell_orders_func
        self.generate_ids_func = generate_ids_func
        self.get_item_name_func = get_item_name_func
        self.fetch_icon_func = fetch_icon_func
        self.create_image_func = create_image_func
        self.format_price_func = format_price_func
        self.current_language = current_language

    async def on_submit(self, interaction: discord.Interaction) -> None:
        """
        Handle modal submission and process items.
        
        Parses items, fetches prices, generates image, and shows deposit confirmation.
        
        Args:
            interaction: Discord interaction object.
        """
        try:
            await interaction.response.defer(ephemeral=True)
            items_str = self.items_input.value

            quality_filter = None
            queries = [q.strip() for q in items_str.split(",") if q.strip()]
            results = []
            total_sum = 0
            not_found_items = []

            await interaction.followup.send(
                self.translation_func("searching").format(percent=0), ephemeral=True
            )

            async with aiohttp.ClientSession() as session:
                for _index, item_str in enumerate(queries, start=1):
                    item_id, lang_used, qtd = self.parse_input_func(item_str)
                    if not item_id:
                        results.append(("-", item_str, "-", "-", 0, item_id, 0, qtd, None))
                        not_found_items.append(item_str)
                    else:
                        eq_ids = self.generate_ids_func(item_id)
                        sell_orders = await self.get_sell_orders_func(
                            eq_ids, forced_quality=quality_filter, lang=self.current_language
                        )
                        if sell_orders:
                            city, quality_text, price, used_id, quality_number = min(
                                sell_orders, key=lambda x: x[2]
                            )
                            official_name = self.get_item_name_func(
                                used_id, self.current_language
                            )
                            tier_number = (
                                int(used_id[1])
                                if len(used_id) > 1 and used_id[1].isdigit()
                                else 4
                            )
                            enchant_number = (
                                int(used_id.split("@")[1]) if "@" in used_id else 0
                            )
                            tier_enchant_str = f"{tier_number}.{enchant_number}"
                            icon = await self.fetch_icon_func(session, used_id, quality_number)
                            results.append(
                                (
                                    tier_enchant_str,
                                    official_name,
                                    quality_text,
                                    city,
                                    price,
                                    used_id,
                                    quality_number,
                                    qtd,
                                    icon,
                                )
                            )
                            total_sum += price * qtd
                        else:
                            results.append(("-", item_str, "-", "-", 0, item_id, 0, qtd, None))
                            not_found_items.append(item_str)

            loop = asyncio.get_running_loop()
            img = await loop.run_in_executor(
                None,
                lambda: self.create_image_func(
                    results, total_sum, lang=self.current_language
                ),
            )

            with BytesIO() as image_binary:
                img.save(image_binary, "PNG")
                image_binary.seek(0)
                image_bytes = image_binary.getvalue()

            discord_file = discord.File(BytesIO(image_bytes), filename="regear_pay.png")

            message_content = self.translation_func("search_done").format(
                total=self.format_price_func(total_sum)
            )

            if not_found_items:
                suggestions_text = "\n\n⚠️ **Itens não encontrados:**\n"
                for item_str in not_found_items:
                    suggestions_text += f"❌ **{item_str}** - Item não encontrado. Verifique se escreveu o nome correto.\n"
                message_content += suggestions_text

            message_content += "\n\n" + self.translation_func("regear_pay_deposit_question")

            deposit_view = DepositConfirmView(
                self.author_id,
                self.target_member,
                total_sum,
                image_bytes,
                self.translation_func,
                self.format_price_func,
            )
            await interaction.followup.send(
                content=message_content, file=discord_file, view=deposit_view, ephemeral=True
            )
        except Exception as e:
            logger.exception(f"❌ Error in ItemsModal.on_submit: {e}")
            await interaction.followup.send(
                f"❌ Erro ao processar itens: {e}", ephemeral=True
            )


class DepositConfirmView(discord.ui.View):
    """
    Confirmation view for depositing regear payment to balance.
    
    Provides Yes/No buttons to confirm whether the regear payment
    should be added to the member's balance.
    
    Attributes:
        author_id: Discord ID of the user who initiated the command.
        target_member: Member who will receive the payment.
        total_sum: Total amount of the regear payment.
        image_bytes: PNG image bytes of the price table.
        translation_func: Function to get translated strings.
        format_price_func: Function to format monetary values.
        add_balance_func: Function to add balance to a user.
        log_channel_id: Optional channel ID for logging.
    """
    
    def __init__(
        self,
        author_id: int,
        target_member: discord.Member,
        total_sum: int,
        image_bytes: bytes,
        translation_func: Callable[[str], str],
        format_price_func: Callable[[int], str],
        add_balance_func: Optional[Callable[[int, int], None]] = None,
        log_channel_id: Optional[int] = None,
    ):
        """
        Initialize the deposit confirmation view.
        
        Args:
            author_id: Discord ID of the command author.
            target_member: Member to receive payment.
            total_sum: Total payment amount.
            image_bytes: Price table image bytes.
            translation_func: Function to get translated text.
            format_price_func: Function to format prices.
            add_balance_func: Optional function to add balance.
            log_channel_id: Optional logging channel ID.
        """
        super().__init__(timeout=120)
        self.author_id = author_id
        self.target_member = target_member
        self.total_sum = int(total_sum)
        self.image_bytes = image_bytes
        self.translation_func = translation_func
        self.format_price_func = format_price_func
        self.add_balance_func = add_balance_func
        self.log_channel_id = log_channel_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """
        Check if the user is authorized to use this view.
        
        Args:
            interaction: Discord interaction object.
            
        Returns:
            True if authorized, False otherwise.
        """
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                self.translation_func("only_command_author_buttons"), ephemeral=True
            )
            return False
        return True

    @discord.ui.button(label="Sim", style=discord.ButtonStyle.green)
    async def deposit_yes(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        Yes button callback - deposits the amount to member's balance.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        try:
            await interaction.response.defer(ephemeral=True)

            if self.add_balance_func:
                self.add_balance_func(self.target_member.id, self.total_sum)

            file_public = discord.File(BytesIO(self.image_bytes), filename="regear_pay.png")
            public_content = self.translation_func("regear_pay_full").format(
                member=self.target_member.mention,
                amount=self.format_price_func(self.total_sum),
            )

            await interaction.followup.send(
                content=public_content, file=file_public, ephemeral=False
            )

            if self.log_channel_id:
                canal = interaction.guild.get_channel(self.log_channel_id)
                if canal:
                    log_message = self.translation_func("log_message_regear_pay_full").format(
                        author=interaction.user.mention,
                        amount=self.format_price_func(self.total_sum),
                        member=self.target_member.mention,
                    )
                    await canal.send(log_message)

            await interaction.followup.send(
                self.translation_func("regear_pay_processed").format(
                    status="deposited", member=self.target_member.mention
                ),
                ephemeral=True,
            )

            self.stop()
        except Exception as e:
            logger.exception(f"❌ Error in DepositConfirmView.deposit_yes: {e}")
            await interaction.followup.send(f"❌ Erro ao depositar: {e}", ephemeral=True)

    @discord.ui.button(label="Não", style=discord.ButtonStyle.gray)
    async def deposit_no(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """
        No button callback - sends image without depositing to balance.
        
        Args:
            interaction: Discord interaction object.
            button: Button that was clicked.
        """
        try:
            await interaction.response.defer(ephemeral=True)

            file_public = discord.File(BytesIO(self.image_bytes), filename="regear_pay.png")
            public_content = self.translation_func("regear_pay_full_no_deposit").format(
                member=self.target_member.mention,
                amount=self.format_price_func(self.total_sum),
            )

            await interaction.followup.send(
                content=public_content, file=file_public, ephemeral=False
            )

            if self.log_channel_id:
                canal = interaction.guild.get_channel(self.log_channel_id)
                if canal:
                    log_message = self.translation_func(
                        "log_message_regear_pay_full_no_deposit"
                    ).format(
                        author=interaction.user.mention,
                        amount=self.format_price_func(self.total_sum),
                        member=self.target_member.mention,
                    )
                    await canal.send(log_message)

            await interaction.followup.send(
                self.translation_func("regear_pay_processed_no_deposit").format(
                    status="not deposited",
                    member=self.target_member.mention,
                ),
                ephemeral=True,
            )

            self.stop()
        except Exception as e:
            logger.exception(f"❌ Error in DepositConfirmView.deposit_no: {e}")
            await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)
