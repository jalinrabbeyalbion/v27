"""
Regear commands for the Albion Online Discord Bot.

This module provides commands for posting regear requests and processing regear payments.
"""

import logging
from typing import Callable, Optional

import discord
from discord import app_commands
from discord.ext import commands

from ..views.regear_views import ItemsModal

logger = logging.getLogger(__name__)


async def topico_autocomplete(
    interaction: discord.Interaction, current: str
) -> list[app_commands.Choice[str]]:
    """
    Autocomplete function for topic selection in regear channels.
    
    Args:
        interaction: Discord interaction object.
        current: Current user input.
        
    Returns:
        List of autocomplete choices.
    """
    try:
        cargo_val = None
        for option in interaction.data.get("options", []):
            if option["name"] == "cargo":
                cargo_val = option.get("value")
                break

        if not cargo_val:
            return []

        cargo_map = {
            "dps": ["⚔️-regear-dps", "regear-dps"],
            "healer": ["💚-regear-healer", "regear-healer"],
            "support": ["🟡-regear-support", "regear-support"],
            "tank": ["🔵-regear-tank", "regear-tank"],
            "bm": ["🐴-regear-bm", "regear-bm"],
            "bomb": ["💣-regear-bomb", "regear-bomb"],
        }
        channel_names = cargo_map.get(cargo_val, [])
        if not channel_names:
            return []

        channel = None
        for channel_name in channel_names:
            channel = discord.utils.get(interaction.guild.text_channels, name=channel_name)
            if channel:
                break

        if not channel:
            return []

        threads = [t for t in list(channel.threads) if not t.archived]
        if not current:
            return [app_commands.Choice(name=t.name, value=t.name) for t in threads[:25]]

        current_low = current.lower()
        filtered = [t for t in threads if current_low in t.name.lower()]
        return [app_commands.Choice(name=t.name, value=t.name) for t in filtered[:25]]
    except Exception:
        return []


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register regear commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - translation_func: Callable[[str], str] - Translation function
                - parse_input_func: Callable - Function to parse user input
                - get_sell_orders_func: Callable - Function to get sell orders
                - generate_ids_func: Callable - Function to generate equivalent IDs
                - get_item_name_func: Callable - Function to get item name by ID
                - fetch_icon_func: Callable - Function to fetch item icon
                - create_image_func: Callable - Function to create price image
                - format_price_func: Callable[[int], str] - Price formatting function
                - balance_service: Balance service instance
                - log_channel_id_getter: Callable[[], Optional[int]] - Get log channel ID
                - current_language: str - Current language code
    """
    translation_func = services["translation_func"]
    parse_input_func = services["parse_input_func"]
    get_sell_orders_func = services["get_sell_orders_func"]
    generate_ids_func = services["generate_ids_func"]
    get_item_name_func = services["get_item_name_func"]
    fetch_icon_func = services["fetch_icon_func"]
    create_image_func = services["create_image_func"]
    format_price_func = services["format_price_func"]
    balance_service = services["balance_service"]
    log_channel_id_getter = services["log_channel_id_getter"]
    get_current_language = services["get_current_language"]
    
    @bot.tree.command(
        name="regear-post",
        description="Enviar pedido de regear (apenas para cargos que você possui)",
    )
    @app_commands.describe(
        cargo="Escolha a função",
        topico="Escolha um tópico aberto (autocomplete)",
        arquivo1="(Opcional) Anexe o primeiro arquivo",
        arquivo2="(Opcional) Anexe o segundo arquivo",
        arquivo3="(Opcional) Anexe o terceiro arquivo",
        arquivo4="(Opcional) Anexe o quarto arquivo",
        arquivo5="(Opcional) Anexe o quinto arquivo",
    )
    @app_commands.choices(
        cargo=[
            app_commands.Choice(name="DPS", value="dps"),
            app_commands.Choice(name="Healer", value="healer"),
            app_commands.Choice(name="Support", value="support"),
            app_commands.Choice(name="Tank", value="tank"),
            app_commands.Choice(name="BM", value="bm"),
            app_commands.Choice(name="Bomb", value="bomb"),
        ]
    )
    @app_commands.autocomplete(topico=topico_autocomplete)
    async def regear_post(
        interaction: discord.Interaction,
        cargo: str,
        topico: str,
        arquivo1: Optional[discord.Attachment] = None,
        arquivo2: Optional[discord.Attachment] = None,
        arquivo3: Optional[discord.Attachment] = None,
        arquivo4: Optional[discord.Attachment] = None,
        arquivo5: Optional[discord.Attachment] = None,
    ) -> None:
        """
        Post a regear request to a CTA thread.
        
        Args:
            interaction: Discord interaction object.
            cargo: Role selection (dps/healer/support/tank/bm/bomb).
            topico: Topic name to post to.
            arquivo1-5: Optional attachments.
        """
        try:
            await interaction.response.defer(ephemeral=True)

            cargo_role_map = {
                "dps": ["⚔️ DPS", "DPS"],
                "healer": ["💚 Healer", "Healer"],
                "support": ["🟡 Support", "Support"],
                "tank": ["🔵 Tank", "Tank"],
                "bm": ["🐴 BM", "BM"],
                "bomb": ["💣 Bomb", "Bomb"],
            }

            cargo_map = {
                "dps": ["⚔️-regear-dps", "regear-dps"],
                "healer": ["💚-regear-healer", "regear-healer"],
                "support": ["🟡-regear-support", "regear-support"],
                "tank": ["🔵-regear-tank", "regear-tank"],
                "bm": ["🐴-regear-bm", "regear-bm"],
                "bomb": ["💣-regear-bomb", "regear-bomb"],
            }

            guild = interaction.guild
            if not guild:
                await interaction.followup.send(
                    translation_func("server_command_only"), ephemeral=True
                )
                return

            role_names = cargo_role_map.get(cargo, [])
            user_has_role = False
            for role_name in role_names:
                role = discord.utils.get(guild.roles, name=role_name)
                if role and role in interaction.user.roles:
                    user_has_role = True
                    break

            if not user_has_role:
                await interaction.followup.send(
                    translation_func("regear_post_no_role").format(role=cargo.upper()),
                    ephemeral=True,
                )
                return

            channel_names = cargo_map.get(cargo, [])
            if not channel_names:
                await interaction.followup.send(
                    translation_func("post_regear_invalid_role"), ephemeral=True
                )
                return

            channel = None
            for channel_name in channel_names:
                channel = discord.utils.get(guild.text_channels, name=channel_name)
                if channel:
                    break

            if not channel:
                await interaction.followup.send(
                    translation_func("post_regear_no_channel").format(role=cargo), ephemeral=True
                )
                return

            thread = None
            for t in channel.threads:
                if t.name == topico and not t.archived:
                    thread = t
                    break

            if not thread:
                available = [t.name for t in list(channel.threads) if not t.archived][:10]
                if available:
                    sample = "\\n".join(f"- {n}" for n in available)
                    await interaction.followup.send(
                        translation_func("thread_not_found_sample").format(
                            topic=topico, channel=channel.mention, sample=sample
                        ),
                        ephemeral=True,
                    )
                else:
                    await interaction.followup.send(
                        translation_func("no_threads_available").format(channel=channel.mention),
                        ephemeral=True,
                    )
                return

            attachments = [
                a for a in [arquivo1, arquivo2, arquivo3, arquivo4, arquivo5] if a is not None
            ]

            if attachments:
                files = []
                for attachment in attachments:
                    file = await attachment.to_file()
                    files.append(file)

                await thread.send(
                    translation_func("thread_post_sent_with_attachments").format(
                        user=interaction.user.mention, count=len(files)
                    ),
                    files=files,
                )
            else:
                await thread.send(
                    translation_func("thread_post_sent_no_attachment").format(
                        user=interaction.user.mention
                    )
                )

            await interaction.followup.send(
                translation_func("post_regear_success").format(thread=thread.name), ephemeral=True
            )
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in regear-post: {e}")
            error_msg = "❌ Bot does not have permission to send messages to the thread or channel"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in regear-post: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in regear-post command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @bot.tree.command(
        name="regear-pay", description="Processa pagamento de regear (admin/Manager O Rebanho)"
    )
    @app_commands.describe(membro="Membro que receberá o pagamento")
    async def regear_pay(interaction: discord.Interaction, membro: discord.Member) -> None:
        """
        Process a regear payment for a member.
        
        Args:
            interaction: Discord interaction object.
            membro: Member to receive payment.
        """
        try:
            if not (
                interaction.user.guild_permissions.administrator
                or discord.utils.get(interaction.user.roles, name="Manager O Rebanho")
            ):
                await interaction.response.send_message(
                    translation_func("regear_pay_no_permission"), ephemeral=True
                )
                return

            current_language = get_current_language()
            items_modal = ItemsModal(
                target_member=membro,
                author_id=interaction.user.id,
                translation_func=translation_func,
                parse_input_func=parse_input_func,
                get_sell_orders_func=get_sell_orders_func,
                generate_ids_func=generate_ids_func,
                get_item_name_func=get_item_name_func,
                fetch_icon_func=fetch_icon_func,
                create_image_func=create_image_func,
                format_price_func=format_price_func,
                current_language=current_language,
            )
            await interaction.response.send_modal(items_modal)
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in regear-pay: {e}")
            error_msg = "❌ Bot does not have permission to send modal or messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in regear-pay: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in regear-pay command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
