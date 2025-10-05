"""
Decorator centralizado para tratamento de erros em comandos Discord.
Elimina duplicação de código e padroniza mensagens de erro.
"""

import logging
import functools
from typing import Callable, Any
import discord
from discord import app_commands

logger = logging.getLogger(__name__)


def handle_command_errors(error_message_key: str = "error.generic"):
    """
    Decorator para tratamento centralizado de erros em comandos Discord.
    
    Args:
        error_message_key: Chave de tradução para mensagem de erro
    
    Returns:
        Decorator function
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(interaction: discord.Interaction, *args, **kwargs) -> Any:
            try:
                return await func(interaction, *args, **kwargs)
            
            except app_commands.MissingPermissions as e:
                logger.error(f"❌ Permission error in {func.__name__}: {e}")
                await interaction.response.send_message(
                    "❌ Você não tem permissão para usar este comando.",
                    ephemeral=True
                )
            
            except app_commands.CommandOnCooldown as e:
                logger.warning(f"⏳ Cooldown in {func.__name__}: {e}")
                await interaction.response.send_message(
                    f"⏳ Aguarde {e.retry_after:.1f}s antes de usar este comando novamente.",
                    ephemeral=True
                )
            
            except discord.NotFound:
                logger.error(f"❌ Resource not found in {func.__name__}")
                await interaction.response.send_message(
                    "❌ Recurso não encontrado. Pode ter sido deletado.",
                    ephemeral=True
                )
            
            except discord.Forbidden:
                logger.error(f"❌ Forbidden action in {func.__name__}")
                await interaction.response.send_message(
                    "❌ O bot não tem permissão para realizar esta ação.",
                    ephemeral=True
                )
            
            except discord.HTTPException as e:
                logger.error(f"❌ Discord HTTP error in {func.__name__}: {e}")
                await interaction.response.send_message(
                    f"❌ Erro na comunicação com Discord: {e.text}",
                    ephemeral=True
                )
            
            except Exception as e:
                logger.exception(f"❌ Unexpected error in {func.__name__}: {e}")
                error_msg = f"❌ Erro inesperado: {str(e)}"
                
                if interaction.response.is_done():
                    await interaction.followup.send(error_msg, ephemeral=True)
                else:
                    await interaction.response.send_message(error_msg, ephemeral=True)
        
        return wrapper
    return decorator


def log_command_usage(func: Callable) -> Callable:
    """Decorator para logar uso de comandos."""
    @functools.wraps(func)
    async def wrapper(interaction: discord.Interaction, *args, **kwargs) -> Any:
        user = interaction.user
        guild = interaction.guild.name if interaction.guild else "DM"
        logger.info(f"📝 {func.__name__} used by {user.name} in {guild}")
        return await func(interaction, *args, **kwargs)
    
    return wrapper
