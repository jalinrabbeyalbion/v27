"""
Albion Online API integration service
"""

import asyncio
import json
import logging
from io import BytesIO
from typing import Optional

import aiohttp
from PIL import Image

logger = logging.getLogger(__name__)


class AlbionAPI:
    """Handles all Albion Online API interactions with caching and rate limiting"""

    def __init__(self, items_json_url: str, cities: list[str], app_context):
        self.items_json_url = items_json_url
        self.cities = cities
        self.items_data: list[dict] | None = None
        self.app_context = app_context

    async def load_items(self) -> None:
        """Load Albion Online items database from official repository"""
        cached = self.app_context.cache_manager.get_item("items_json")
        if cached:
            self.items_data = cached
            logger.info("✅ items.json loaded from cache")
            return
        
        try:
            session = await self.app_context.get_http_session()
            await self.app_context.rate_limiter.acquire()
            
            async with session.get(self.items_json_url, timeout=20) as r:
                text = await r.text()
                self.items_data = json.loads(text)
            
            self.app_context.cache_manager.set_item("items_json", self.items_data)
            logger.info("✅ items.json downloaded and cached successfully")
        except Exception as e:
            logger.error(f"❌ Failed to download items.json: {e}")
            raise

    async def fetch_price(
        self, session: aiohttp.ClientSession, url: str, params: dict, item_id: str, translator
    ) -> list[tuple]:
        """Fetch price data for a single item"""
        cache_key = f"price_{item_id}_{params.get('qualities', '')}"
        cached = self.app_context.cache_manager.get_price(cache_key)
        
        if cached:
            logger.debug(f"💰 Using cached price for {item_id}")
            return cached
        
        result = []
        try:
            await self.app_context.rate_limiter.acquire()
            
            async with session.get(url, params=params, timeout=10) as response:
                data = await response.json()
                if data:
                    for entry in data:
                        city = entry.get("city")
                        sell_price = entry.get("sell_price_min")
                        quality = entry.get("quality")

                        if sell_price and sell_price > 0 and quality:
                            qnum = int(quality)
                            if qnum == 1:
                                continue

                            qname = translator.get_quality_translation(qnum)
                            result.append((city, qname, sell_price, item_id, qnum))
            
            if result:
                self.app_context.cache_manager.set_price(cache_key, result)
                
        except Exception as e:
            logger.error(f"❌ Error fetching {item_id}: {e}")

        return result

    async def get_sell_orders(
        self, item_ids: list[str], forced_quality: int | None, lang: str, translator
    ) -> list[tuple]:
        """Get sell orders for multiple items"""
        results = []

        if isinstance(item_ids, str):
            item_ids = [item_ids]

        session = await self.app_context.get_http_session()
        tasks = []
        
        for item_id in item_ids:
            url = f"https://www.albion-online-data.com/api/v2/stats/prices/{item_id}.json"

            if forced_quality:
                qualities = [str(forced_quality)]
            else:
                qualities = [str(q) for q in range(2, 6)]

            params = {
                "locations": ",".join(self.cities),
                "qualities": ",".join(qualities),
            }

            tasks.append(self.fetch_price(session, url, params, item_id, translator))

        all_results = await asyncio.gather(*tasks)
        for res in all_results:
            results.extend(res)

        return results

    async def fetch_icon(self, item_id: str, max_retries: int = 3) -> Image.Image | None:
        """Fetch item icon from Albion Online CDN"""
        used_id = item_id.split("@")[0]
        
        cached = self.app_context.cache_manager.get_icon(used_id)
        if cached:
            logger.debug(f"🖼️  Using cached icon for {used_id}")
            return cached
        
        icon_url = f"https://render.albiononline.com/v1/item/{used_id}.png"

        for attempt in range(max_retries):
            try:
                session = await self.app_context.get_http_session()
                await self.app_context.rate_limiter.acquire()
                
                async with session.get(icon_url, timeout=10) as response:
                    if response.status == 200:
                        icon_bytes = await response.read()
                        icon = Image.open(BytesIO(icon_bytes))
                        icon = icon.resize((50, 50))
                        
                        self.app_context.cache_manager.set_icon(used_id, icon)
                        return icon
                    elif response.status == 404:
                        logger.warning(f"⚠️  Icon not found for {used_id}")
                        return None
            except Exception as e:
                logger.warning(
                    f"⚠️  Error fetching icon for {used_id} (attempt {attempt + 1}/{max_retries}): {e}"
                )

            if attempt < max_retries - 1:
                await asyncio.sleep(0.5)

        logger.error(f"❌ Failed to fetch icon for {used_id} after {max_retries} attempts")
        return None
