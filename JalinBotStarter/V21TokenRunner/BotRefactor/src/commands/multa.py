"""
Multa (fine) management commands for the Albion Online Discord Bot.

This module provides commands for adding, removing, and managing multa permissions.
"""

import logging
from typing import Callable, Optional

import discord
from discord import app_commands
from discord.ext import commands

logger = logging.getLogger(__name__)


async def check_and_update_multado_role(
    guild: discord.Guild,
    member: discord.Member,
    balance: int,
    thread: Optional[discord.Thread],
    translation_func: Callable[[str], str],
    format_price_func: Callable[[int], str],
) -> None:
    """
    Check and update the Multado role based on member balance.
    
    Args:
        guild: Discord guild instance.
        member: Member to check role for.
        balance: Current balance of the member.
        thread: Optional thread to send messages to.
        translation_func: Function to get translated text.
        format_price_func: Function to format prices.
    """
    multado_role = discord.utils.get(guild.roles, name="Multado")
    if not multado_role:
        multado_role = await guild.create_role(
            name="Multado", color=discord.Color.from_rgb(255, 0, 0)
        )

    multas_channel = discord.utils.get(guild.text_channels, name="💸-multas")
    if not multas_channel:
        multas_channel = discord.utils.get(guild.text_channels, name="multas")

    if balance < 0:
        if multado_role not in member.roles:
            await member.add_roles(multado_role)
            target = thread if thread else multas_channel
            if target:
                await target.send(
                    translation_func("multado_role_added").format(
                        member=member.mention, balance=format_price_func(balance)
                    )
                )
    else:
        if multado_role in member.roles:
            await member.remove_roles(multado_role)
            target = thread if thread else multas_channel
            if target:
                await target.send(
                    translation_func("multado_role_removed").format(
                        member=member.mention, balance=format_price_func(balance)
                    )
                )


def register_commands(bot: commands.Bot, services: dict) -> None:
    """
    Register multa commands with the bot.
    
    Args:
        bot: Discord bot instance.
        services: Dictionary containing service instances and dependencies.
            Required keys:
                - multa_service: Multa service instance
                - balance_service: Balance service instance
                - translation_func: Callable[[str], str] - Translation function
                - format_price_func: Callable[[int], str] - Price formatting function
                - log_channel_id_getter: Callable[[], Optional[int]] - Get log channel ID
    """
    multa_service = services["multa_service"]
    balance_service = services["balance_service"]
    translation_func = services["translation_func"]
    format_price_func = services["format_price_func"]
    log_channel_id_getter = services["log_channel_id_getter"]

    @bot.tree.command(
        name="multa-add", description="Aplicar multa a um membro (reduz saldo e cria tópico)"
    )
    @app_commands.describe(
        membro="Membro que receberá a multa",
        valor="Valor da multa",
        motivo="Motivo da multa (OBRIGATÓRIO)",
    )
    async def multa_add(
        interaction: discord.Interaction, membro: discord.Member, valor: int, motivo: str
    ) -> None:
        """
        Apply a fine to a member.
        
        Args:
            interaction: Discord interaction object.
            membro: Member to apply fine to.
            valor: Amount of the fine.
            motivo: Reason for the fine.
        """
        try:
            if not multa_service.has_permission(interaction.user):
                await interaction.response.send_message(
                    translation_func("no_permission"), ephemeral=True
                )
                return

            await interaction.response.defer(ephemeral=False)

            saldo_atual = balance_service.get_balance(membro.id)
            balance_service.remove_balance(membro.id, valor)
            novo_saldo = balance_service.get_balance(membro.id)

            multas_channel = discord.utils.get(interaction.guild.text_channels, name="💸-multas")
            if not multas_channel:
                multas_channel = discord.utils.get(interaction.guild.text_channels, name="multas")

            if not multas_channel:
                await interaction.followup.send(
                    translation_func("multa_channel_not_found"), ephemeral=True
                )
                return

            channel_message = await multas_channel.send(
                translation_func("multa_channel_notification").format(
                    member=membro.mention,
                    value=format_price_func(valor),
                    applied_by=interaction.user.mention,
                    reason=motivo,
                    thread="(creating thread...)",
                )
            )

            thread_name = f"Multa - {membro.display_name} - {format_price_func(valor)}"
            thread = await channel_message.create_thread(name=thread_name, auto_archive_duration=1440)

            await channel_message.edit(
                content=translation_func("multa_channel_notification").format(
                    member=membro.mention,
                    value=format_price_func(valor),
                    applied_by=interaction.user.mention,
                    reason=motivo,
                    thread=thread.mention,
                )
            )

            if saldo_atual > valor:
                mensagem_topico = translation_func("multa_topic_balance_sufficient").format(
                    member=membro.mention,
                    value=format_price_func(valor),
                    applied_by=interaction.user.mention,
                    reason=motivo,
                )
            elif saldo_atual > 0 and saldo_atual < valor:
                valor_restante = valor - saldo_atual
                mensagem_topico = translation_func("multa_topic_balance_insufficient").format(
                    member=membro.mention,
                    value=format_price_func(valor),
                    applied_by=interaction.user.mention,
                    reason=motivo,
                    remaining=format_price_func(valor_restante),
                )
            else:
                mensagem_topico = translation_func("multa_topic_balance_zero").format(
                    member=membro.mention,
                    value=format_price_func(valor),
                    applied_by=interaction.user.mention,
                    reason=motivo,
                )

            await thread.send(mensagem_topico)

            await interaction.followup.send(
                translation_func("multa_success").format(
                    member=membro.mention, amount=format_price_func(valor)
                ),
                ephemeral=True,
            )

            log_channel_id = log_channel_id_getter()
            if log_channel_id:
                canal = interaction.guild.get_channel(log_channel_id)
                if canal:
                    await canal.send(
                        translation_func("log_message_multa").format(
                            author=interaction.user.mention,
                            amount=format_price_func(valor),
                            member=membro.mention,
                            reason=f" - Motivo: {motivo}",
                        )
                    )

            await check_and_update_multado_role(
                interaction.guild, membro, novo_saldo, thread, translation_func, format_price_func
            )
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in multa-add: {e}")
            error_msg = "❌ Bot does not have permission to create threads or send messages in multas channel"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in multa-add: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in multa-add command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @bot.tree.command(
        name="multa-remove", description="Remove multa e restaura o saldo de um membro"
    )
    @app_commands.describe(
        membro="Membro que terá a multa removida", valor="Valor da multa a ser removido"
    )
    async def multa_remove(
        interaction: discord.Interaction, membro: discord.Member, valor: int
    ) -> None:
        """
        Remove a fine from a member.
        
        Args:
            interaction: Discord interaction object.
            membro: Member to remove fine from.
            valor: Amount to restore.
        """
        try:
            if not multa_service.has_permission(interaction.user):
                await interaction.response.send_message(
                    translation_func("no_permission"), ephemeral=True
                )
                return

            saldo_atual = balance_service.get_balance(membro.id)

            class MultaRemoveConfirmView(discord.ui.View):
                def __init__(self, author_id: int):
                    super().__init__(timeout=60)
                    self.author_id = author_id

                async def interaction_check(self, interaction_check: discord.Interaction) -> bool:
                    if interaction_check.user.id != self.author_id:
                        await interaction_check.response.send_message(
                            translation_func("only_command_author_buttons"), ephemeral=True
                        )
                        return False
                    return True

                @discord.ui.button(label="Confirmar", style=discord.ButtonStyle.green)
                async def confirm(
                    self, interaction_btn: discord.Interaction, button: discord.ui.Button
                ):
                    balance_service.add_balance(membro.id, valor)
                    novo_saldo = balance_service.get_balance(membro.id)

                    await interaction_btn.response.send_message(
                        translation_func("multa_remove_success").format(
                            member=membro.mention,
                            amount=format_price_func(valor),
                            new_balance=format_price_func(novo_saldo),
                        ),
                        ephemeral=False,
                    )

                    log_channel_id = log_channel_id_getter()
                    if log_channel_id:
                        canal = interaction_btn.guild.get_channel(log_channel_id)
                        if canal:
                            await canal.send(
                                translation_func("log_message_multa_remove").format(
                                    author=interaction_btn.user.mention,
                                    amount=format_price_func(valor),
                                    member=membro.mention,
                                )
                            )

                    await check_and_update_multado_role(
                        interaction_btn.guild,
                        membro,
                        novo_saldo,
                        None,
                        translation_func,
                        format_price_func,
                    )
                    self.stop()

                @discord.ui.button(label="Cancelar", style=discord.ButtonStyle.gray)
                async def cancel(self, interaction_btn: discord.Interaction, button: discord.ui.Button):
                    await interaction_btn.response.send_message(
                        translation_func("multa_remove_cancelled"), ephemeral=True
                    )
                    self.stop()

            view = MultaRemoveConfirmView(interaction.user.id)
            await interaction.response.send_message(
                translation_func("multa_remove_confirm").format(
                    member=membro.mention,
                    amount=format_price_func(valor),
                    current_balance=format_price_func(saldo_atual),
                ),
                view=view,
                ephemeral=True,
            )
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in multa-remove: {e}")
            error_msg = "❌ Bot does not have permission to send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in multa-remove: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in multa-remove command: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    # Multa permissions command group
    multa_perms_group = app_commands.Group(
        name="multa-perms", description="Manage multa permissions (Admin/Manager only)"
    )

    @multa_perms_group.command(name="add", description="Grant multa permissions to a member or role")
    @app_commands.describe(
        member="(Optional) Member to grant multa permissions",
        role="(Optional) Role to grant multa permissions",
    )
    async def multa_perms_add(
        interaction: discord.Interaction,
        member: Optional[discord.Member] = None,
        role: Optional[discord.Role] = None,
    ) -> None:
        """
        Grant multa permissions to a member or role.
        
        Args:
            interaction: Discord interaction object.
            member: Optional member to grant permissions to.
            role: Optional role to grant permissions to.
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

            if not member and not role:
                await interaction.response.send_message(
                    "❌ Please provide either a member or a role.", ephemeral=True
                )
                return

            if member and role:
                await interaction.response.send_message(
                    "❌ Please provide either a member OR a role, not both.", ephemeral=True
                )
                return

            if member:
                permissions = multa_service.permissions
                if member.id in permissions.get("members", []):
                    await interaction.response.send_message(
                        f"❌ {member.mention} already has multa permissions.", ephemeral=True
                    )
                    return

                multa_service.add_user_permission(member.id)
                await interaction.response.send_message(
                    f"✅ Multa permissions granted to {member.mention}.", ephemeral=True
                )

            elif role:
                permissions = multa_service.permissions
                if role.id in permissions.get("roles", []):
                    await interaction.response.send_message(
                        f"❌ {role.mention} already has multa permissions.", ephemeral=True
                    )
                    return

                if "roles" not in multa_service.permissions:
                    multa_service.permissions["roles"] = []
                multa_service.permissions["roles"].append(role.id)
                multa_service.save()
                
                await interaction.response.send_message(
                    f"✅ Multa permissions granted to {role.mention}.", ephemeral=True
                )

        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in multa-perms add: {e}")
            error_msg = "❌ Bot does not have permission to send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in multa-perms add: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in multa-perms add: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @multa_perms_group.command(
        name="remove", description="Revoke multa permissions from a member or role"
    )
    @app_commands.describe(
        member="(Optional) Member to revoke multa permissions from",
        role="(Optional) Role to revoke multa permissions from",
    )
    async def multa_perms_remove(
        interaction: discord.Interaction,
        member: Optional[discord.Member] = None,
        role: Optional[discord.Role] = None,
    ) -> None:
        """
        Revoke multa permissions from a member or role.
        
        Args:
            interaction: Discord interaction object.
            member: Optional member to revoke permissions from.
            role: Optional role to revoke permissions from.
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

            if not member and not role:
                await interaction.response.send_message(
                    "❌ Please provide either a member or a role.", ephemeral=True
                )
                return

            if member and role:
                await interaction.response.send_message(
                    "❌ Please provide either a member OR a role, not both.", ephemeral=True
                )
                return

            if member:
                permissions = multa_service.permissions
                if member.id not in permissions.get("members", []):
                    await interaction.response.send_message(
                        f"❌ {member.mention} does not have multa permissions.", ephemeral=True
                    )
                    return

                multa_service.remove_user_permission(member.id)
                await interaction.response.send_message(
                    f"✅ Multa permissions revoked from {member.mention}.", ephemeral=True
                )

            elif role:
                permissions = multa_service.permissions
                if role.id not in permissions.get("roles", []):
                    await interaction.response.send_message(
                        f"❌ {role.mention} does not have multa permissions.", ephemeral=True
                    )
                    return

                multa_service.permissions["roles"].remove(role.id)
                multa_service.save()
                await interaction.response.send_message(
                    f"✅ Multa permissions revoked from {role.mention}.", ephemeral=True
                )

        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in multa-perms remove: {e}")
            error_msg = "❌ Bot does not have permission to send messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in multa-perms remove: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in multa-perms remove: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    @multa_perms_group.command(
        name="list", description="Show all members/roles with multa permissions"
    )
    async def multa_perms_list(interaction: discord.Interaction) -> None:
        """
        List all members and roles with multa permissions.
        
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

            permissions = multa_service.permissions

            embed = discord.Embed(
                title="🔐 Multa Permissions",
                description="Members and roles authorized to use multa commands",
                color=discord.Color.blue(),
            )

            member_list = []
            for member_id in permissions.get("members", []):
                member = interaction.guild.get_member(member_id)
                if member:
                    member_list.append(member.mention)
                else:
                    member_list.append(f"Unknown Member (ID: {member_id})")

            role_list = []
            for role_id in permissions.get("roles", []):
                role = interaction.guild.get_role(role_id)
                if role:
                    role_list.append(role.mention)
                else:
                    role_list.append(f"Unknown Role (ID: {role_id})")

            embed.add_field(
                name="👥 Authorized Members",
                value="\n".join(member_list) if member_list else "None",
                inline=False,
            )

            embed.add_field(
                name="🎭 Authorized Roles",
                value="\n".join(role_list) if role_list else "None",
                inline=False,
            )

            embed.set_footer(
                text="Note: Administrators and Manager O Rebanho always have multa permissions"
            )

            await interaction.response.send_message(embed=embed, ephemeral=True)
        except discord.errors.Forbidden as e:
            logger.error(f"❌ Permission error in multa-perms list: {e}")
            error_msg = "❌ Bot does not have permission to send embeds or messages"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except ValueError as e:
            logger.warning(f"Validation error in multa-perms list: {e}")
            error_msg = f"❌ Invalid input: {str(e)}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)
        except Exception as e:
            logger.exception(f"❌ Unexpected error in multa-perms list: {type(e).__name__}: {e}")
            error_msg = f"❌ Error: {type(e).__name__}"
            if not interaction.response.is_done():
                await interaction.response.send_message(error_msg, ephemeral=True)
            else:
                await interaction.followup.send(error_msg, ephemeral=True)

    bot.tree.add_command(multa_perms_group)
