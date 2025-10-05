"""
Rate Limiter global para controlar requisições à API do Albion.
Previne bloqueios da API (HTTP 429) e gerencia filas de requisições.
"""

import asyncio
import time
import logging
from collections import deque
from typing import Optional

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter assíncrono com fila de espera."""
    
    def __init__(self, max_requests: int = 300, time_window: int = 60):
        """
        Inicializa o rate limiter.
        
        Args:
            max_requests: Número máximo de requisições permitidas
            time_window: Janela de tempo em segundos (padrão: 60s)
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = deque()
        self.lock = asyncio.Lock()
        
        logger.info(f"✅ Rate Limiter initialized: {max_requests} req/{time_window}s")
    
    async def acquire(self, priority: int = 0) -> None:
        """
        Aguarda até que seja permitido fazer uma requisição.
        
        Args:
            priority: Prioridade da requisição (maior = mais urgente)
        """
        async with self.lock:
            now = time.time()
            
            while self.requests and self.requests[0] <= now - self.time_window:
                self.requests.popleft()
            
            if len(self.requests) >= self.max_requests:
                wait_time = self.requests[0] + self.time_window - now
                logger.warning(f"⏳ Rate limit reached. Waiting {wait_time:.2f}s...")
                await asyncio.sleep(wait_time)
                
                while self.requests and self.requests[0] <= time.time() - self.time_window:
                    self.requests.popleft()
            
            self.requests.append(time.time())
    
    def reset(self) -> None:
        """Reseta o rate limiter."""
        self.requests.clear()
        logger.info("🔄 Rate limiter reset")
    
    def get_stats(self) -> dict:
        """Retorna estatísticas do rate limiter."""
        now = time.time()
        recent = sum(1 for t in self.requests if t > now - self.time_window)
        
        return {
            "recent_requests": recent,
            "max_requests": self.max_requests,
            "time_window": self.time_window,
            "usage_percent": (recent / self.max_requests * 100) if self.max_requests > 0 else 0,
        }
