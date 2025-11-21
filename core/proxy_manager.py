"""
Gestor de Proxies
=================
Maneja la rotación y validación de proxies móviles para requests a TikTok
"""

import os
import random
from typing import List, Optional, Dict
from collections import defaultdict
from core.utils import log_info, log_error, log_warning, log_debug, validate_proxy_format


class ProxyManager:
    """
    Gestiona un pool de proxies con rotación automática y failover
    Soporta HTTP, HTTPS y SOCKS5
    """
    
    def __init__(self, proxies_file: str, rotation_threshold: int = 15):
        """
        Inicializa el gestor de proxies
        
        Args:
            proxies_file: Ruta al archivo de proxies (uno por línea)
            rotation_threshold: Número de requests antes de rotar proxy
        """
        self.proxies_file = proxies_file
        self.rotation_threshold = rotation_threshold
        
        self.proxies: List[str] = []
        self.current_proxy_index = 0
        self.request_count = 0
        
        # Estadísticas por proxy
        self.proxy_stats: Dict[str, Dict] = defaultdict(lambda: {
            'requests': 0,
            'successes': 0,
            'failures': 0,
            'banned': False
        })
        
        # Cargar proxies desde archivo
        self._load_proxies()
    
    def _load_proxies(self) -> None:
        """Carga la lista de proxies desde el archivo"""
        try:
            if not os.path.exists(self.proxies_file):
                log_warning(f"Archivo de proxies no encontrado: {self.proxies_file}")
                log_warning("El bot funcionará sin proxies (puede ser detectado)")
                return
            
            with open(self.proxies_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Filtrar líneas vacías y comentarios
            proxies = []
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    if validate_proxy_format(line):
                        proxies.append(line)
                    else:
                        log_warning(f"Proxy con formato inválido ignorado: {line}")
            
            self.proxies = proxies
            
            if self.proxies:
                log_info(f"✓ Cargados {len(self.proxies)} proxies válidos")
            else:
                log_warning("No se encontraron proxies válidos en el archivo")
        
        except Exception as e:
            log_error(f"Error cargando proxies: {e}")
            self.proxies = []
    
    def has_proxies(self) -> bool:
        """Verifica si hay proxies disponibles"""
        return len(self.proxies) > 0
    
    def get_proxy_count(self) -> int:
        """Retorna el número de proxies disponibles"""
        active_proxies = [p for p in self.proxies if not self.proxy_stats[p]['banned']]
        return len(active_proxies)
    
    def get_current_proxy(self) -> Optional[str]:
        """
        Obtiene el proxy actual sin rotación
        
        Returns:
            Proxy actual o None si no hay proxies
        """
        if not self.proxies:
            return None
        
        # Buscar el siguiente proxy no baneado
        attempts = 0
        max_attempts = len(self.proxies)
        
        while attempts < max_attempts:
            proxy = self.proxies[self.current_proxy_index]
            
            if not self.proxy_stats[proxy]['banned']:
                return proxy
            
            # Si está baneado, intentar con el siguiente
            self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxies)
            attempts += 1
        
        log_error("Todos los proxies están baneados!")
        return None
    
    def get_next_proxy(self, force_rotation: bool = False) -> Optional[str]:
        """
        Obtiene el siguiente proxy con rotación automática
        
        Args:
            force_rotation: Forzar rotación inmediata
        
        Returns:
            Próximo proxy o None si no hay proxies
        """
        if not self.proxies:
            return None
        
        self.request_count += 1
        
        # Rotar si se alcanzó el threshold o si se fuerza
        if force_rotation or self.request_count >= self.rotation_threshold:
            self._rotate_proxy()
            self.request_count = 0
        
        return self.get_current_proxy()
    
    def _rotate_proxy(self) -> None:
        """Rota al siguiente proxy disponible"""
        old_index = self.current_proxy_index
        self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxies)
        
        old_proxy = self.proxies[old_index] if self.proxies else "None"
        new_proxy = self.get_current_proxy()
        
        log_debug(f"Rotación de proxy: {self._mask_proxy(old_proxy)} → {self._mask_proxy(new_proxy)}")
    
    def get_random_proxy(self) -> Optional[str]:
        """
        Obtiene un proxy aleatorio (sin seguir el orden de rotación)
        
        Returns:
            Proxy aleatorio o None
        """
        if not self.proxies:
            return None
        
        # Filtrar proxies no baneados
        active_proxies = [p for p in self.proxies if not self.proxy_stats[p]['banned']]
        
        if not active_proxies:
            log_error("No hay proxies activos disponibles")
            return None
        
        return random.choice(active_proxies)
    
    def format_proxy_for_requests(self, proxy: Optional[str]) -> Optional[Dict[str, str]]:
        """
        Formatea un proxy para uso con la librería requests
        
        Args:
            proxy: String del proxy en formato protocolo://user:pass@ip:port
        
        Returns:
            Dict compatible con requests o None
        """
        if not proxy:
            return None
        
        # requests espera un dict con 'http' y 'https' keys
        return {
            'http': proxy,
            'https': proxy,
        }
    
    def record_success(self, proxy: Optional[str]) -> None:
        """
        Registra un request exitoso para un proxy
        
        Args:
            proxy: Proxy que tuvo éxito
        """
        if proxy:
            self.proxy_stats[proxy]['requests'] += 1
            self.proxy_stats[proxy]['successes'] += 1
            log_debug(f"✓ Proxy exitoso: {self._mask_proxy(proxy)}")
    
    def record_failure(self, proxy: Optional[str], ban: bool = False) -> None:
        """
        Registra un request fallido para un proxy
        
        Args:
            proxy: Proxy que falló
            ban: Si True, marca el proxy como baneado
        """
        if proxy:
            self.proxy_stats[proxy]['requests'] += 1
            self.proxy_stats[proxy]['failures'] += 1
            
            if ban:
                self.proxy_stats[proxy]['banned'] = True
                log_warning(f"⚠ Proxy baneado: {self._mask_proxy(proxy)}")
            else:
                log_debug(f"✗ Proxy falló: {self._mask_proxy(proxy)}")
    
    def get_proxy_stats(self, proxy: str) -> Dict:
        """Obtiene las estadísticas de un proxy específico"""
        return self.proxy_stats[proxy]
    
    def get_all_stats(self) -> Dict[str, Dict]:
        """Obtiene estadísticas de todos los proxies"""
        return dict(self.proxy_stats)
    
    def print_stats(self) -> None:
        """Imprime estadísticas de todos los proxies"""
        if not self.proxy_stats:
            log_info("No hay estadísticas de proxies disponibles")
            return
        
        log_info("\n" + "="*60)
        log_info("ESTADÍSTICAS DE PROXIES")
        log_info("="*60)
        
        for proxy, stats in self.proxy_stats.items():
            masked_proxy = self._mask_proxy(proxy)
            status = "🚫 BANEADO" if stats['banned'] else "✓ Activo"
            success_rate = (stats['successes'] / stats['requests'] * 100) if stats['requests'] > 0 else 0
            
            log_info(f"\n{masked_proxy} - {status}")
            log_info(f"  Requests: {stats['requests']}")
            log_info(f"  Exitosos: {stats['successes']}")
            log_info(f"  Fallidos: {stats['failures']}")
            log_info(f"  Tasa de éxito: {success_rate:.1f}%")
        
        log_info("="*60 + "\n")
    
    def _mask_proxy(self, proxy: Optional[str]) -> str:
        """
        Enmascara la información sensible del proxy para logs
        
        Args:
            proxy: String del proxy
        
        Returns:
            Proxy enmascarado
        """
        if not proxy:
            return "None"
        
        try:
            # Extraer solo el host:port, ocultar credenciales
            if '@' in proxy:
                protocol = proxy.split('://')[0]
                host_part = proxy.split('@')[1]
                return f"{protocol}://***:***@{host_part}"
            return proxy
        except:
            return "***"
    
    def reset_stats(self) -> None:
        """Reinicia todas las estadísticas de proxies"""
        self.proxy_stats.clear()
        log_info("Estadísticas de proxies reiniciadas")
    
    def unban_all(self) -> None:
        """Desmarca todos los proxies como no baneados"""
        for proxy in self.proxy_stats:
            self.proxy_stats[proxy]['banned'] = False
        log_info("Todos los proxies han sido desbaneados")
    
    def reload_proxies(self) -> None:
        """Recarga la lista de proxies desde el archivo"""
        log_info("Recargando lista de proxies...")
        self._load_proxies()
        self.current_proxy_index = 0
        self.request_count = 0


# ============================================================================
# FUNCIONES DE CONVENIENCIA
# ============================================================================

def create_proxy_manager(proxies_file: str, rotation_threshold: int = 15) -> ProxyManager:
    """
    Crea un gestor de proxies
    
    Args:
        proxies_file: Ruta al archivo de proxies
        rotation_threshold: Requests antes de rotar
    
    Returns:
        Instancia de ProxyManager
    """
    manager = ProxyManager(proxies_file, rotation_threshold)
    
    if not manager.has_proxies():
        log_warning("⚠ ADVERTENCIA: No hay proxies configurados")
        log_warning("⚠ El bot funcionará sin proxies (alto riesgo de detección)")
        log_warning(f"⚠ Agrega proxies en: {proxies_file}")
    
    return manager


def test_proxy(proxy: str, timeout: int = 5) -> bool:
    """
    Prueba si un proxy funciona
    
    Args:
        proxy: String del proxy
        timeout: Timeout en segundos
    
    Returns:
        True si el proxy funciona, False en caso contrario
    """
    import requests
    
    try:
        proxies = {'http': proxy, 'https': proxy}
        response = requests.get(
            'http://httpbin.org/ip',
            proxies=proxies,
            timeout=timeout
        )
        return response.status_code == 200
    except:
        return False
