"""
Sistema de cooldown para prevenir spam de comandos repetidos.
Bloqueia execução do mesmo comando pelo usuário por um período.
"""

import time
import logging
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


class Debouncer:
    """Cooldown simples para comandos Discord - previne spam."""
    
    def __init__(self, cooldown_time: int = 3):
        """
        Inicializa o cooldown.
        
        Args:
            cooldown_time: Tempo em segundos para cooldown (padrão: 3s)
        """
        self.cooldown_time = cooldown_time
        self.last_calls: Dict[Tuple[int, str], float] = {}
        
        logger.info(f"✅ Debouncer initialized: {cooldown_time}s cooldown")
    
    def can_execute(self, user_id: int, command: str) -> bool:
        """
        Verifica se comando pode ser executado (cooldown passou).
        
        Args:
            user_id: ID do usuário Discord
            command: Nome do comando + parâmetros (para criar chave única)
        
        Returns:
            True se pode executar, False se em cooldown
        """
        key = (user_id, command)
        now = time.time()
        
        if key in self.last_calls:
            last_time = self.last_calls[key]
            
            if now - last_time < self.cooldown_time:
                logger.info(f"⚡ Cooldown active: {command} for user {user_id}")
                return False
        
        self.last_calls[key] = now
        return True
    
    def clear_user(self, user_id: int) -> None:
        """Remove cache de um usuário específico."""
        keys_to_remove = [k for k in self.last_calls.keys() if k[0] == user_id]
        for key in keys_to_remove:
            del self.last_calls[key]
    
    def clear_all(self) -> None:
        """Limpa todo o cache de debounce."""
        self.last_calls.clear()
        logger.info("🗑️  Debouncer cache cleared")
    
    def cleanup_old(self, max_age: int = 300) -> None:
        """
        Remove entradas antigas do cache.
        
        Args:
            max_age: Idade máxima em segundos (padrão: 5 min)
        """
        now = time.time()
        keys_to_remove = [
            k for k, t in self.last_calls.items() 
            if now - t > max_age
        ]
        
        for key in keys_to_remove:
            del self.last_calls[key]
        
        if keys_to_remove:
            logger.debug(f"🧹 Cleaned {len(keys_to_remove)} old cooldown entries")
