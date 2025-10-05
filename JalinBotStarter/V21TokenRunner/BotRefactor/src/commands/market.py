"""
Market price checking command for the Albion Online Discord Bot.

This module provides the /build-price command for checking item prices.
"""

import asyncio
import logging
from io import BytesIO
from typing import Callable

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

logger = logging.getLogger(__name__)


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register market commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - albion_api: AlbionAPI service instance
                - translation_func: Callable[[str], str] - Translation function
                - format_price_func: Callable[[int], str] - Price formatting function
                - parse_input_func: Callable - Function to parse user input
                - generate_ids_func: Callable - Function to generate equivalent IDs
                - get_item_name_func: Callable - Function to get item name by ID
                - create_image_func: Callable - Function to create price image
                - quality_autocomplete_func: Callable - Quality autocomplete function
                - current_language: str - Current language code
                - app_context: AppContext - Application context with debouncer
    """
    albion_api = services["albion_api"]
    translation_func = services["translation_func"]
    format_price_func = services["format_price_func"]
    parse_input_func = services["parse_input_func"]
    generate_ids_func = services["generate_ids_func"]
    get_item_name_func = services["get_item_name_func"]
    create_image_func = services["create_image_func"]
    quality_autocomplete_func = services["quality_autocomplete_func"]
    get_current_language = services["get_current_language"]
    app_context = services.get("app_context")
    
    @bot.tree.command(
        name="build-price", description="Search Albion Online item build prices with autocomplete"
    )
    @app_commands.describe(itens="Comma-separated items like: 'iron ore, t5_hunter 2, sword 5 5.1'")
    @app_commands.autocomplete(quality=quality_autocomplete_func)
    async def build_price(
        interaction: discord.Interaction, itens: str, quality: str = None
    ) -> None:
        """
        Search for item prices in Albion Online.
        
        Args:
            interaction: Discord interaction object.
            itens: Comma-separated list of items to search for.
            quality: Optional quality filter.
        """
        try:
            current_language = get_current_language()
            
            if app_context:
                command_key = f"build_price:{itens}:{quality}:{current_language}"
                if not app_context.debouncer.can_execute(interaction.user.id, command_key):
                    await interaction.response.send_message(
                        "⏳ Aguarde alguns segundos antes de executar o mesmo comando novamente.",
                        ephemeral=True
                    )
                    return
            
            quality_filter = int(quality) if quality else None
            queries = [q.strip() for q in itens.split(",") if q.strip()]
            results = []
            total_sum = 0
            not_found_items = []

            await interaction.response.send_message(
                translation_func("searching").format(percent=0), ephemeral=False
            )
            async with aiohttp.ClientSession() as session:
                for index, item_str in enumerate(queries, start=1):
                    item_id, lang_used, qtd = parse_input_func(item_str)
                    if not item_id:
                        results.append(("-", item_str, "-", "-", 0, item_id, 0, qtd, None))
                        not_found_items.append(item_str)
                    else:
                        eq_ids = generate_ids_func(item_id)
                        sell_orders = await albion_api.get_sell_orders(
                            eq_ids, forced_quality=quality_filter, lang=current_language, translator=services["translator"]
                        )
                        if sell_orders:
                            city, quality_text, price, used_id, quality_number = min(
                                sell_orders, key=lambda x: x[2]
                            )
                            official_name = get_item_name_func(used_id, current_language)
                            tier_number = (
                                int(used_id[1]) if len(used_id) > 1 and used_id[1].isdigit() else 4
                            )
                            enchant_number = int(used_id.split("@")[1]) if "@" in used_id else 0
                            tier_enchant_str = f"{tier_number}.{enchant_number}"
                            icon = await albion_api.fetch_icon(session, used_id, quality_number)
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
                    percent = int((index / max(1, len(queries))) * 100)
                    try:
                        await interaction.edit_original_response(
                            content=translation_func("searching").format(percent=percent)
                        )
                    except Exception:
                        pass

            loop = asyncio.get_running_loop()
            img = await loop.run_in_executor(
                None,
                lambda: create_image_func(results, total_sum, lang=current_language),
            )
            with BytesIO() as image_binary:
                img.save(image_binary, "PNG")
                image_binary.seek(0)
                discord_file = discord.File(fp=image_binary, filename="build_price.png")

                message_content = translation_func("search_done").format(
                    total=format_price_func(total_sum)
                )

                if not_found_items:
                    suggestions_text = "\n\n⚠️ **Itens não encontrados:**\n"
                    for item_str in not_found_items:
                        suggestions_text += f"❌ **{item_str}** - Item não encontrado. Verifique se escreveu o nome correto.\n"
                    message_content += suggestions_text

                try:
                    await interaction.edit_original_response(
                        content=message_content, attachments=[discord_file]
                    )
                except Exception:
                    await interaction.followup.send(content=message_content, file=discord_file)
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in build-price: {e}")
            error_msg = "❌ Bot does not have permission to send messages or edit responses"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in build-price: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except aiohttp.ClientError as e:
            logger.error(f"Network error in build-price: {e}")
            error_msg = "❌ Network error: Unable to fetch item data from Albion API. Please try again later."
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in build-price command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
