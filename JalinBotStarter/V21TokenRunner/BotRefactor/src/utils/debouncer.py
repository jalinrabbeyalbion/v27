"""
Sistema de debouncing para prevenir spam de comandos repetidos.
Retorna resultados cacheados quando usuário usa mesmo comando rapidamente.
"""

import time
import logging
from typing import Any, Optional, Dict, Tuple
from collections import defaultdict

logger = logging.getLogger(__name__)


class Debouncer:
    """Debouncer para comandos Discord - previne spam e retorna cache."""
    
    def __init__(self, debounce_time: int = 3):
        """
        Inicializa o debouncer.
        
        Args:
            debounce_time: Tempo em segundos para debounce (padrão: 3s)
        """
        self.debounce_time = debounce_time
        self.last_calls: Dict[Tuple[int, str], Tuple[float, Any]] = {}
        
        logger.info(f"✅ Debouncer initialized: {debounce_time}s window")
    
    def check_and_update(self, user_id: int, command: str, result: Optional[Any] = None) -> Tuple[bool, Optional[Any]]:
        """
        Verifica se comando deve ser executado ou retornar cache.
        
        Args:
            user_id: ID do usuário Discord
            command: Nome do comando + parâmetros (para criar chave única)
            result: Resultado a armazenar (se fornecido)
        
        Returns:
            Tuple[should_execute, cached_result]
            - should_execute: True se deve executar comando
            - cached_result: Resultado cacheado (se disponível)
        """
        key = (user_id, command)
        now = time.time()
        
        if key in self.last_calls:
            last_time, last_result = self.last_calls[key]
            
            if now - last_time < self.debounce_time:
                logger.info(f"⚡ Debounced: {command} for user {user_id}")
                return False, last_result
        
        if result is not None:
            self.last_calls[key] = (now, result)
        
        return True, None
    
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
            k for k, (t, _) in self.last_calls.items() 
            if now - t > max_age
        ]
        
        for key in keys_to_remove:
            del self.last_calls[key]
        
        if keys_to_remove:
            logger.debug(f"🧹 Cleaned {len(keys_to_remove)} old debounce entries")
