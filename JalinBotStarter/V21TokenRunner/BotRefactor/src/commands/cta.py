"""
CTA (Call to Arms) commands for the Albion Online Discord Bot.

This module provides commands for opening and closing CTA threads.
"""

import asyncio
import logging
import re
from datetime import datetime
from typing import Callable

import discord
from discord import app_commands
from discord.ext import commands

logger = logging.getLogger(__name__)


class CTACloseSelect(discord.ui.Select):
    """Dropdown select for choosing which CTA threads to close."""

    def __init__(self, cta_groups: dict, translation_func: Callable[[str], str]):
        """
        Initialize the CTA close selector.
        
        Args:
            cta_groups: Dictionary mapping CTA labels to list of threads.
            translation_func: Function to get translated text.
        """
        self.cta_groups = cta_groups
        self.translation_func = translation_func
        
        options = []
        for cta_label, threads in cta_groups.items():
            option = discord.SelectOption(
                label=cta_label,
                description=f"{len(threads)} threads",
                value=cta_label,
            )
            options.append(option)

        super().__init__(
            placeholder="Select CTAs to close...",
            min_values=1,
            max_values=min(len(options), 25),
            options=options,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        """Handle CTA selection and close selected threads."""
        try:
            await interaction.response.defer(ephemeral=True)

            selected_ctas = self.values
            closed_count = 0

            for cta_label in selected_ctas:
                threads = self.cta_groups.get(cta_label, [])

                for thread in threads:
                    try:
                        role_mention = None
                        if thread.parent:
                            channel_name = thread.parent.name
                            role_mapping = {
                                "⚔️-regear-dps": "⚔️ DPS",
                                "💚-regear-healer": "💚 Healer",
                                "🟡-regear-support": "🟡 Support",
                                "🔵-regear-tank": "🔵 Tank",
                                "🐴-regear-bm": "🐴 BM",
                                "💣-regear-bomb": "💣 Bomb",
                                "regear-dps": "DPS",
                                "regear-healer": "Healer",
                                "regear-support": "Support",
                                "regear-tank": "Tank",
                                "regear-bm": "BM",
                                "regear-bomb": "Bomb",
                            }
                            role_name = role_mapping.get(channel_name, "")
                            if role_name:
                                role = discord.utils.get(interaction.guild.roles, name=role_name)
                                if role:
                                    role_mention = role.mention

                        if role_mention:
                            await thread.send(
                                f"🔒 Os Regears para esse CTA foram encerrados. Caso tenha esquecido de postar, ou qualquer outro motivo, abra um ticket ou mande mensagem para {role_mention}."
                            )
                        else:
                            await thread.send(self.translation_func("cta_close_final_message"))

                        await asyncio.sleep(1)
                        await thread.edit(archived=True, locked=True)
                        closed_count += 1
                    except Exception as e:
                        logger.error(f"Erro ao fechar thread {thread.name}: {e}")

            if closed_count > 0:
                await interaction.followup.send(
                    self.translation_func("cta_close_success").format(count=closed_count),
                    ephemeral=False,
                )
            else:
                await interaction.followup.send(
                    self.translation_func("cta_close_no_threads"), ephemeral=True
                )

            self.view.stop()
        except Exception as e:
            logger.error(f"❌ Error in CTACloseSelect callback: {e}")
            await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)


class CTACloseView(discord.ui.View):
    """View containing the CTA close selector."""

    def __init__(
        self, cta_groups: dict, author_id: int, translation_func: Callable[[str], str]
    ):
        """
        Initialize the CTA close view.
        
        Args:
            cta_groups: Dictionary mapping CTA labels to list of threads.
            author_id: Discord ID of the command author.
            translation_func: Function to get translated text.
        """
        super().__init__(timeout=120)
        self.author_id = author_id
        self.add_item(CTACloseSelect(cta_groups, translation_func))

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Check if the interacting user is the command author."""
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "❌ Only the command author can use these buttons.", ephemeral=True
            )
            return False
        return True


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register CTA commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - cta_service: CTA service instance
                - translation_func: Callable[[str], str] - Translation function
    """
    cta_service = services["cta_service"]
    translation_func = services["translation_func"]

    @bot.tree.command(
        name="cta-open", description="Cria tópicos de CTA em todos os canais de regear"
    )
    @app_commands.describe(data="Data do CTA (dd/mm/yyyy)", hora="Hora do CTA (hh:mm)")
    async def cta_open(interaction: discord.Interaction, data: str, hora: str) -> None:
        """
        Create CTA threads in all regear channels.
        
        Args:
            interaction: Discord interaction object.
            data: Date in dd/mm/yyyy format.
            hora: Time in hh:mm format.
        """
        try:
            await interaction.response.defer(ephemeral=False)

            try:
                dt = datetime.strptime(f"{data} {hora}", "%d/%m/%Y %H:%M")
            except ValueError as e:
                logger.warning(f"Validation error in cta-open (invalid date/time format): {e}")
                await interaction.followup.send(
                    translation_func("cta_invalid_format"), ephemeral=True
                )
                return

            guild = interaction.guild
            if not guild:
                await interaction.followup.send(
                    translation_func("server_command_only"), ephemeral=True
                )
                return

            created_threads = await cta_service.create_cta_threads(guild, data, hora)
            expected_count = len(cta_service.ROLE_CHANNEL_MAPPING)

            if not created_threads:
                await interaction.followup.send(
                    "❌ Failed to create CTA threads. Check if regear channels and roles exist.",
                    ephemeral=True,
                )
            elif len(created_threads) < expected_count:
                await interaction.followup.send(
                    f"⚠️ Created {len(created_threads)}/{expected_count} threads. Some channels may be missing.\n"
                    f"CTA {data} {hora} UTC",
                    ephemeral=False,
                )
            else:
                await interaction.followup.send(
                    translation_func("cta_open_success").format(
                        count=len(created_threads), date=data, time=hora
                    ),
                    ephemeral=False,
                )
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in cta-open: {e}")
            error_msg = "❌ Bot does not have permission to create threads or send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in cta-open: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in cta-open command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @bot.tree.command(
        name="cta-close",
        description="Fecha tópicos de CTA - mostra lista unificada de todos os CTAs abertos",
    )
    async def cta_close(interaction: discord.Interaction) -> None:
        """
        Close CTA threads across all regear channels.
        
        Args:
            interaction: Discord interaction object.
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

            guild = interaction.guild
            if not guild:
                await interaction.response.send_message(
                    translation_func("server_command_only"), ephemeral=True
                )
                return

            channel_names = [
                "⚔️-regear-dps",
                "💚-regear-healer",
                "🟡-regear-support",
                "🔵-regear-tank",
                "🐴-regear-bm",
                "💣-regear-bomb",
                "regear-dps",
                "regear-healer",
                "regear-support",
                "regear-tank",
                "regear-bm",
                "regear-bomb",
            ]

            cta_groups = {}

            for channel_name in channel_names:
                channel = discord.utils.get(guild.text_channels, name=channel_name)
                if not channel:
                    continue

                for thread in channel.threads:
                    if thread.name.startswith("CTA") and not thread.archived:
                        match = re.search(r"CTA (\d{2}/\d{2}/\d{4}) (\d{2}:\d{2})", thread.name)
                        if match:
                            thread_date = match.group(1)
                            thread_time = match.group(2)
                            cta_label = f"CTA {thread_date} {thread_time}"

                            if cta_label not in cta_groups:
                                cta_groups[cta_label] = []
                            cta_groups[cta_label].append(thread)

            if not cta_groups:
                await interaction.response.send_message(
                    translation_func("cta_close_no_threads"), ephemeral=True
                )
                return

            total_threads = sum(len(threads) for threads in cta_groups.values())
            view = CTACloseView(cta_groups, interaction.user.id, translation_func)

            await interaction.response.send_message(
                f"📋 **Selecione os tópicos de CTA que deseja fechar:**\n\n"
                f"Total de CTAs diferentes: {len(cta_groups)}\n"
                f"Total de canais: {total_threads}",
                view=view,
                ephemeral=True,
            )
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in cta-close: {e}")
            error_msg = "❌ Bot does not have permission to close threads or send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in cta-close: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in cta-close command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
