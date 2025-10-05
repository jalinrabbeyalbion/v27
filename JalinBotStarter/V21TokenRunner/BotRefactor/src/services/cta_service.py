"""
CTA (Call to Arms) service for managing CTA threads.
"""

import asyncio
import logging
import re
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Optional

import discord

logger = logging.getLogger(__name__)


class CTAService:
    """
    Service for managing CTA (Call to Arms) threads.
    
    Handles creation, scheduling, and closing of CTA threads across multiple
    regear channels with automatic cleanup.
    
    Attributes:
        translation_func: Function to get translated strings
        role_channel_mapping: Mapping of channel names to role names
    """
    
    MAX_CONCURRENT_OPERATIONS = 3
    
    ROLE_CHANNEL_MAPPING = {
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
    
    def __init__(
        self,
        translation_func: Callable[[str], str],
    ):
        """
        Initialize the CTA service.
        
        Args:
            translation_func: Function to get translated text
        """
        self.translation_func = translation_func
    
    async def _create_thread_with_semaphore(
        self,
        semaphore: asyncio.Semaphore,
        guild: discord.Guild,
        channel_name: str,
        role_name: str,
        date: str,
        time: str,
        dt: datetime,
    ) -> Optional[discord.Thread]:
        """
        Create a single CTA thread with semaphore control.
        
        Args:
            semaphore: Semaphore to control concurrency
            guild: Discord guild
            channel_name: Name of the channel
            role_name: Name of the role
            date: CTA date string
            time: CTA time string
            dt: Parsed datetime object
            
        Returns:
            Created thread or None if failed
        """
        async with semaphore:
            channel = discord.utils.get(guild.text_channels, name=channel_name)
            role = discord.utils.get(guild.roles, name=role_name)
            
            if not channel:
                logger.warning(f"⚠️ Channel '{channel_name}' not found - skipping CTA thread creation")
                return None
            if not role:
                logger.warning(f"⚠️ Role '{role_name}' not found - skipping CTA thread creation")
                return None
            
            try:
                thread_name = f"CTA {date} {time} UTC {role_name}"
                thread = await channel.create_thread(
                    name=thread_name,
                    type=discord.ChannelType.public_thread,
                    auto_archive_duration=1440,
                )
                
                await thread.send(
                    self.translation_func("cta_thread_initial_message").format(
                        role=role.mention
                    )
                )
                
                delay = (dt + timedelta(hours=24) - datetime.now()).total_seconds()
                if delay > 0:
                    asyncio.create_task(self._close_thread_later(thread, delay))
                
                logger.info(f"✅ Created CTA thread in {channel_name}")
                return thread
                
            except Exception as e:
                logger.error(f"❌ Failed to create thread in {channel_name}: {e}")
                return None
    
    async def create_cta_threads(
        self,
        guild: discord.Guild,
        date: str,
        time: str,
    ) -> List[discord.Thread]:
        """
        Create CTA threads in all regear channels with rate limiting.
        
        Args:
            guild: Discord guild where threads will be created
            date: CTA date in dd/mm/yyyy format
            time: CTA time in hh:mm format
            
        Returns:
            List of created thread objects
        """
        try:
            dt = datetime.strptime(f"{date} {time}", "%d/%m/%Y %H:%M")
        except ValueError:
            raise ValueError(self.translation_func("cta_invalid_format"))
        
        logger.info(f"🚀 Starting CTA thread creation for {date} {time}")
        
        semaphore = asyncio.Semaphore(self.MAX_CONCURRENT_OPERATIONS)
        
        tasks = [
            self._create_thread_with_semaphore(
                semaphore, guild, channel_name, role_name, date, time, dt
            )
            for channel_name, role_name in self.ROLE_CHANNEL_MAPPING.items()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        created_threads = [
            thread for thread in results
            if thread is not None and not isinstance(thread, Exception)
        ]
        
        logger.info(f"✅ CTA thread creation completed: {len(created_threads)}/{len(tasks)} threads created")
        
        return created_threads
    
    async def _close_thread_later(self, thread: discord.Thread, delay: float) -> None:
        """
        Close a thread after a specified delay.
        
        Args:
            thread: Thread to close
            delay: Delay in seconds before closing
        """
        await asyncio.sleep(delay)
        try:
            await thread.send(self.translation_func("cta_thread_closing_message"))
            await asyncio.sleep(2)
            await thread.edit(archived=True, locked=True)
            logger.info(f"✅ Auto-closed CTA thread after 24h: {thread.name}")
        except Exception as e:
            logger.exception(f"❌ Error auto-closing thread {thread.name}: {e}")
    
    def get_open_cta_groups(
        self,
        guild: discord.Guild,
    ) -> Dict[str, List[discord.Thread]]:
        """
        Get all open CTA threads grouped by date/time.
        
        Args:
            guild: Discord guild to search
            
        Returns:
            Dictionary mapping CTA labels to lists of threads
            Format: {"CTA 02/10/2025 12:00": [thread1, thread2, ...]}
        """
        cta_groups = {}
        
        channel_names = list(self.ROLE_CHANNEL_MAPPING.keys())
        
        for channel_name in channel_names:
            channel = discord.utils.get(guild.text_channels, name=channel_name)
            if not channel:
                continue
            
            for thread in channel.threads:
                if thread.name.startswith("CTA") and not thread.archived:
                    # Parse thread name: "CTA dd/mm/yyyy hh:mm UTC Role"
                    match = re.search(r"CTA (\d{2}/\d{2}/\d{4}) (\d{2}:\d{2})", thread.name)
                    if match:
                        thread_date = match.group(1)
                        thread_time = match.group(2)
                        cta_label = f"CTA {thread_date} {thread_time}"
                        
                        if cta_label not in cta_groups:
                            cta_groups[cta_label] = []
                        cta_groups[cta_label].append(thread)
        
        return cta_groups
    
    async def _close_thread_with_semaphore(
        self,
        semaphore: asyncio.Semaphore,
        thread: discord.Thread,
        guild: discord.Guild,
    ) -> bool:
        """
        Close a single CTA thread with semaphore control.
        
        Args:
            semaphore: Semaphore to control concurrency
            thread: Thread to close
            guild: Discord guild
            
        Returns:
            True if closed successfully, False otherwise
        """
        async with semaphore:
            if not thread or thread.archived:
                return False
            
            try:
                role_mention = self._get_role_mention_for_thread(thread, guild)
                
                if role_mention:
                    await thread.send(
                        f"🔒 Os Regears para esse CTA foram encerrados. "
                        f"Caso tenha esquecido de postar, ou qualquer outro motivo, "
                        f"abra um ticket ou mande mensagem para {role_mention}."
                    )
                else:
                    await thread.send(self.translation_func("cta_close_final_message"))
                
                await asyncio.sleep(1)
                await thread.edit(archived=True, locked=True)
                logger.info(f"✅ Closed CTA thread: {thread.name}")
                return True
                
            except Exception as e:
                logger.error(f"❌ Failed to close thread {thread.name}: {e}")
                return False
    
    async def close_cta_threads(
        self,
        threads: List[discord.Thread],
        guild: discord.Guild,
    ) -> int:
        """
        Close a list of CTA threads with rate limiting.
        
        Args:
            threads: List of threads to close
            guild: Discord guild
            
        Returns:
            Number of threads successfully closed
        """
        logger.info(f"🚀 Starting CTA thread closure: {len(threads)} threads to close")
        
        semaphore = asyncio.Semaphore(self.MAX_CONCURRENT_OPERATIONS)
        
        tasks = [
            self._close_thread_with_semaphore(semaphore, thread, guild)
            for thread in threads
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        closed_count = sum(
            1 for result in results
            if result is True
        )
        
        logger.info(f"✅ CTA thread closure completed: {closed_count}/{len(threads)} threads closed")
        
        return closed_count
    
    def _get_role_mention_for_thread(
        self,
        thread: discord.Thread,
        guild: discord.Guild,
    ) -> Optional[str]:
        """
        Get the role mention for a CTA thread based on its parent channel.
        
        Args:
            thread: Thread to get role for
            guild: Discord guild
            
        Returns:
            Role mention string or None
        """
        if not thread.parent:
            return None
        
        channel_name = thread.parent.name
        role_name = self.ROLE_CHANNEL_MAPPING.get(channel_name, "")
        
        if role_name:
            role = discord.utils.get(guild.roles, name=role_name)
            if role:
                return role.mention
        
        return None
