"""
Albion Online Discord Bot - Streamlined Main Entry Point

This module initializes the bot, sets up all services, and registers all commands.
"""

import asyncio
import logging
from datetime import datetime, timedelta

import discord
from discord.ext import commands, tasks

from .config import config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
from .context import app_context
from .database.balance_repository import BalanceRepository
from .database.json_storage import JSONStorage
from .database.multa_repository import MultaRepository
from .database.role_repository import RoleRepository
from .services.albion_api import AlbionAPI
from .services.balance_service import BalanceService
from .services.cta_service import CTAService
from .services.multa_service import MultaService
from .services.regear_service import RegearService
from .services.role_service import RoleService
from .utils.autocomplete import AutocompleteManager
from .utils.formatters import format_price, generate_equivalent_ids
from .utils.image_generator import create_price_image
from .utils.translations import T, get_quality_translation, get_quality_choices
from .types import ServicesDict

from .commands import language, balance, market, regear, cta, multa, setup, docs


def create_bot() -> commands.Bot:
    """
    Create and configure Discord bot with required intents.
    
    Returns:
        Configured Discord bot instance
    """
    intents = discord.Intents.default()
    intents.message_content = True
    intents.guilds = True
    intents.members = True
    intents.reactions = True
    
    bot = commands.Bot(command_prefix="!", intents=intents)
    return bot


def initialize_storage_and_repositories() -> tuple[JSONStorage, BalanceRepository, MultaRepository, RoleRepository]:
    """
    Initialize JSON storage and all repositories.
    
    Returns:
        Tuple of (storage, balance_repo, multa_repo, role_repo)
    """
    storage = JSONStorage()
    balance_repo = BalanceRepository(storage)
    multa_repo = MultaRepository(storage)
    role_repo = RoleRepository(storage)
    
    return storage, balance_repo, multa_repo, role_repo


def _translation_wrapper(key: str) -> str:
    """
    Wrapper for translation function that always returns a string.
    
    Args:
        key: Translation key
        
    Returns:
        Translated string
    """
    result = T(key, app_context.current_language)
    if isinstance(result, str):
        return result
    return str(result)


def initialize_services(
    storage: JSONStorage,
    balance_repo: BalanceRepository,
    multa_repo: MultaRepository,
    role_repo: RoleRepository
) -> dict:
    """
    Initialize all bot services.
    
    Args:
        storage: JSON storage instance
        balance_repo: Balance repository instance
        multa_repo: Multa repository instance
        role_repo: Role repository instance
        
    Returns:
        Dictionary containing all service instances
    """
    balance_service = BalanceService(balance_repo)
    multa_service = MultaService(storage)
    
    albion_api = AlbionAPI(config.ITEMS_JSON_URL, config.CITIES, app_context)
    
    regear_service = RegearService(
        balance_repository=balance_repo,
        translation_func=_translation_wrapper,
        format_price_func=format_price
    )
    
    cta_service = CTAService(translation_func=_translation_wrapper)
    
    role_service = RoleService(
        translation_func=_translation_wrapper,
        role_selection_data_file=config.ROLE_SELECTION_DATA_FILE
    )
    
    autocomplete_manager = AutocompleteManager()
    
    return {
        "balance_service": balance_service,
        "multa_service": multa_service,
        "regear_service": regear_service,
        "cta_service": cta_service,
        "role_service": role_service,
        "albion_api": albion_api,
        "autocomplete_manager": autocomplete_manager,
        "balance_repo": balance_repo,
        "multa_repo": multa_repo,
        "role_repo": role_repo,
    }


def setup_event_handlers(bot: commands.Bot, services: dict):
    """
    Setup bot event handlers.
    
    Args:
        bot: Discord bot instance
        services: Dictionary of service instances
    """
    role_service = services["role_service"]
    balance_service = services["balance_service"]
    
    @tasks.loop(minutes=5)
    async def check_multados_task():
        """Background task to check and update Multado role based on negative balances."""
        try:
            for guild in bot.guilds:
                multado_role = discord.utils.get(guild.roles, name="Multado")
                if not multado_role:
                    continue
                
                all_balances = balance_service.get_all_balances()
                
                for user_id_str, balance in all_balances.items():
                    member = guild.get_member(int(user_id_str))
                    if not member:
                        continue
                    
                    if balance < 0 and multado_role not in member.roles:
                        try:
                            await member.add_roles(multado_role)
                            logger.info(f"✅ Auto-added Multado role to {member.name} (balance: {balance})")
                        except Exception as e:
                            logger.error(f"❌ Error adding Multado role to {member.name}: {e}")
                    
                    elif balance >= 0 and multado_role in member.roles:
                        try:
                            await member.remove_roles(multado_role)
                            logger.info(f"✅ Auto-removed Multado role from {member.name} (balance: {balance})")
                        except Exception as e:
                            logger.error(f"❌ Error removing Multado role from {member.name}: {e}")
        
        except Exception as e:
            logger.error(f"❌ Error in check_multados_task: {e}")
    
    @bot.event
    async def on_ready():
        """Handle bot ready event - sync commands and setup role selection."""
        try:
            await bot.tree.sync()
            logger.info(f"✅ Bot connected as {bot.user}")
            logger.info(f"✅ Commands synced successfully")
            
            await auto_setup_role_selection(bot, role_service)
            
            if not check_multados_task.is_running():
                check_multados_task.start()
                
        except Exception as e:
            logger.error(f"❌ Error in on_ready: {e}")
    
    @bot.event
    async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
        """Handle reaction add for role selection (legacy support)."""
        if payload.user_id == bot.user.id:
            return
        
        if (role_service.role_selection_message_id and 
            payload.message_id == role_service.role_selection_message_id):
            
            guild = bot.get_guild(payload.guild_id)
            if not guild:
                return
            
            member = guild.get_member(payload.user_id)
            if not member:
                return
            
            emoji_str = str(payload.emoji)
            role_name = config.ROLE_EMOJI_MAPPING.get(emoji_str)
            
            if role_name:
                role = discord.utils.get(guild.roles, name=role_name)
                if role:
                    try:
                        current_role_count = sum(
                            1 for r in member.roles 
                            if r.name in config.ROLE_EMOJI_MAPPING.values()
                        )
                        
                        if current_role_count >= 2:
                            channel = guild.get_channel(payload.channel_id)
                            if channel:
                                try:
                                    message = await channel.fetch_message(payload.message_id)
                                    await message.remove_reaction(payload.emoji, member)
                                except Exception:
                                    pass
                            return
                        
                        await member.add_roles(role)
                        logger.info(f"✅ Assigned role {role_name} to {member.name}")
                    except Exception as e:
                        logger.error(f"❌ Error assigning role: {e}")
    
    @bot.event
    async def on_raw_reaction_remove(payload: discord.RawReactionActionEvent):
        """Prevent role removal via reactions - re-add the reaction."""
        if payload.user_id == bot.user.id:
            return
        
        if (role_service.role_selection_message_id and 
            payload.message_id == role_service.role_selection_message_id):
            
            guild = bot.get_guild(payload.guild_id)
            if not guild:
                return
            
            channel = guild.get_channel(payload.channel_id)
            if not channel:
                return
            
            try:
                message = await channel.fetch_message(payload.message_id)
                await message.add_reaction(payload.emoji)
            except Exception as e:
                logger.error(f"❌ Error re-adding reaction: {e}")


async def auto_setup_role_selection(bot: commands.Bot, role_service: RoleService):
    """
    Automatically setup role selection if data exists.
    
    Args:
        bot: Discord bot instance
        role_service: Role service instance
    """
    if not role_service.role_selection_message_id or not role_service.role_selection_channel_id:
        logger.info("ℹ️  No role selection data - skipping auto-setup")
        return
    
    try:
        for guild in bot.guilds:
            channel = guild.get_channel(role_service.role_selection_channel_id)
            if channel:
                message = await channel.fetch_message(role_service.role_selection_message_id)
                
                for emoji in config.ROLE_EMOJI_MAPPING.keys():
                    await message.add_reaction(emoji)
                
                logger.info(f"✅ Role selection auto-setup completed in {channel.name}")
                break
    except discord.NotFound:
        logger.warning("⚠️  Role selection message not found - may have been deleted")
    except Exception as e:
        logger.error(f"❌ Error in auto_setup_role_selection: {e}")


def register_all_commands(bot: commands.Bot, services: dict):
    """
    Register all bot commands.
    
    Args:
        bot: Discord bot instance
        services: Dictionary of service instances
    """
    translation_func = lambda key, **kwargs: T(key, app_context.current_language, **kwargs)
    autocomplete_mgr = services["autocomplete_manager"]
    albion_api = services["albion_api"]
    
    services_dict = {
        "lang_options": config.LANG_OPTIONS,
        "translation_func": translation_func,
        "set_language_func": lambda lang: setattr(app_context, "current_language", lang),
        "balance_service": services["balance_service"],
        "multa_service": services["multa_service"],
        "regear_service": services["regear_service"],
        "cta_service": services["cta_service"],
        "role_service": services["role_service"],
        "albion_api": albion_api,
        "format_price_func": format_price,
        "log_channel_id_getter": lambda: app_context.log_money_channel_id,
        "log_channel_id_setter": lambda cid: setattr(app_context, "log_money_channel_id", cid),
        "current_language": app_context.current_language,
        "get_current_language": lambda: app_context.current_language,
        "parse_input_func": autocomplete_mgr.parse_user_input,
        "generate_ids_func": generate_equivalent_ids,
        "get_item_name_func": autocomplete_mgr.get_item_name_by_id,
        "create_image_func": create_price_image,
        "quality_autocomplete_func": quality_autocomplete,
        "get_sell_orders_func": lambda item_ids, forced_quality, lang, translator: albion_api.get_sell_orders(
            item_ids, forced_quality, lang, translator
        ),
        "fetch_icon_func": albion_api.fetch_icon,
        "translator": type('obj', (object,), {
            'get_quality_translation': lambda qnum: get_quality_translation(qnum, app_context.current_language)
        })(),
        "auto_setup_role_selection": lambda: auto_setup_role_selection(bot, services["role_service"]),
        "app_context": app_context,
    }
    
    language.register_commands(bot, services_dict)
    balance.register_commands(bot, services_dict)
    market.register_commands(bot, services_dict)
    regear.register_commands(bot, services_dict)
    cta.register_commands(bot, services_dict)
    multa.register_commands(bot, services_dict)
    setup.register_commands(bot, services_dict)
    docs.register_commands(bot, services_dict)
    
    logger.info("✅ All commands registered")


async def quality_autocomplete(interaction: discord.Interaction, current: str):
    """Autocomplete for quality selection."""
    choices = get_quality_choices(app_context.current_language)
    from discord import app_commands
    return [app_commands.Choice(name=c["name"], value=c["value"]) for c in choices]


async def main():
    """
    Main entry point - initialize bot and start.
    """
    if not config.DISCORD_BOT_TOKEN:
        logger.error("❌ DISCORD_BOT_TOKEN not found in environment variables")
        logger.info("💡 Please set the DISCORD_BOT_TOKEN in Replit Secrets")
        return
    
    logger.info("🚀 Starting Albion Online Discord Bot...")
    logger.info("📊 Optimization features enabled:")
    logger.info("  ✅ HTTP Session reuse for better performance")
    logger.info("  ✅ Cache system (5min for prices, 24h for items)")
    logger.info("  ✅ Rate limiting (300 req/min)")
    logger.info("  ✅ Debouncing (3s window)")
    
    bot = create_bot()
    storage, balance_repo, multa_repo, role_repo = initialize_storage_and_repositories()
    services = initialize_services(storage, balance_repo, multa_repo, role_repo)
    
    logger.info("📦 Loading Albion items data...")
    await services["albion_api"].load_items()
    app_context.items_data = services["albion_api"].items_data
    
    services["autocomplete_manager"].set_items_data(app_context.items_data)
    services["autocomplete_manager"].set_current_language(app_context.current_language)
    
    setup_event_handlers(bot, services)
    register_all_commands(bot, services)
    
    logger.info("✅ Bot initialization complete")
    
    try:
        await bot.start(config.DISCORD_BOT_TOKEN)
    finally:
        await app_context.cleanup()
        logger.info("🛑 Bot cleanup complete")


if __name__ == "__main__":
    asyncio.run(main())
