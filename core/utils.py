"""
Módulo de utilidades generales
===============================
Funciones auxiliares para el bot de TikTok
"""

import time
import random
import re
from datetime import datetime
from typing import Optional
from colorama import Fore, Style, init

# Inicializar colorama para Windows
init(autoreset=True)


# ============================================================================
# FUNCIONES DE LOGGING
# ============================================================================

def log_info(message: str) -> None:
    """Log de información general"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"{Fore.CYAN}[{timestamp}] [INFO]{Style.RESET_ALL} {message}")


def log_success(message: str) -> None:
    """Log de operación exitosa"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"{Fore.GREEN}[{timestamp}] [SUCCESS]{Style.RESET_ALL} {message}")


def log_error(message: str) -> None:
    """Log de error"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"{Fore.RED}[{timestamp}] [ERROR]{Style.RESET_ALL} {message}")


def log_warning(message: str) -> None:
    """Log de advertencia"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"{Fore.YELLOW}[{timestamp}] [WARNING]{Style.RESET_ALL} {message}")


def log_debug(message: str) -> None:
    """Log de debug (solo si DEBUG_MODE está activo)"""
    from config import DEBUG_MODE
    if DEBUG_MODE:
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{Fore.MAGENTA}[{timestamp}] [DEBUG]{Style.RESET_ALL} {message}")


def log_stats(views_sent: int, errors: int, success_rate: float) -> None:
    """Log de estadísticas"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}[{timestamp}] ESTADÍSTICAS")
    print(f"{Fore.CYAN}{'='*60}")
    print(f"{Fore.GREEN}✓ Views enviadas: {views_sent}")
    print(f"{Fore.RED}✗ Errores: {errors}")
    print(f"{Fore.YELLOW}⚡ Tasa de éxito: {success_rate:.2f}%")
    print(f"{Fore.CYAN}{'='*60}\n{Style.RESET_ALL}")


# ============================================================================
# FUNCIONES DE SLEEP Y DELAYS
# ============================================================================

def random_sleep(min_seconds: float, max_seconds: float) -> None:
    """
    Sleep aleatorio entre min y max segundos
    Simula comportamiento humano
    """
    sleep_time = random.uniform(min_seconds, max_seconds)
    log_debug(f"Sleeping for {sleep_time:.2f} seconds")
    time.sleep(sleep_time)


def human_sleep() -> None:
    """Sleep con patrón humano usando valores de config"""
    from config import SLEEP_MIN, SLEEP_MAX
    random_sleep(SLEEP_MIN, SLEEP_MAX)


def batch_pause() -> None:
    """Pausa entre batches de requests"""
    from config import BATCH_PAUSE_MIN, BATCH_PAUSE_MAX
    pause_time = random.uniform(BATCH_PAUSE_MIN, BATCH_PAUSE_MAX)
    log_info(f"Pausa entre batches: {pause_time:.1f}s")
    time.sleep(pause_time)


# ============================================================================
# FUNCIONES DE TIMESTAMPS
# ============================================================================

def get_timestamp_ms() -> int:
    """Obtiene timestamp en milisegundos"""
    return int(time.time() * 1000)


def get_timestamp_seconds() -> int:
    """Obtiene timestamp en segundos"""
    return int(time.time())


def add_jitter_to_timestamp(timestamp: int, max_jitter_ms: int = 500) -> int:
    """
    Añade jitter (variación aleatoria) a un timestamp
    Para evitar detección de patrones
    """
    from config import ADD_TIMESTAMP_JITTER
    if ADD_TIMESTAMP_JITTER:
        jitter = random.randint(-max_jitter_ms, max_jitter_ms)
        return timestamp + jitter
    return timestamp


# ============================================================================
# FUNCIONES DE PARSEO DE URLs
# ============================================================================

def extract_video_id(url: str) -> Optional[str]:
    """
    Extrae el ID del video desde una URL de TikTok
    
    Formatos soportados:
    - https://www.tiktok.com/@user/video/1234567890123456789
    - https://vm.tiktok.com/XXXXXXXXX/
    - https://vt.tiktok.com/XXXXXXXXX/
    """
    # Patrón para URLs estándar
    pattern1 = r'/video/(\d+)'
    match = re.search(pattern1, url)
    if match:
        return match.group(1)
    
    # Patrón para URLs cortas (requeriría seguir redirect)
    pattern2 = r'(vm|vt)\.tiktok\.com/([A-Za-z0-9]+)'
    match = re.search(pattern2, url)
    if match:
        log_warning("URL corta detectada. Puede requerir resolución de redirect.")
        return match.group(2)
    
    log_error(f"No se pudo extraer ID del video de: {url}")
    return None


def validate_video_url(url: str) -> bool:
    """Valida si la URL es una URL válida de TikTok"""
    tiktok_domains = ['tiktok.com', 'vm.tiktok.com', 'vt.tiktok.com']
    return any(domain in url for domain in tiktok_domains)


# ============================================================================
# FUNCIONES DE GENERACIÓN ALEATORIA
# ============================================================================

def generate_random_hex(length: int = 16) -> str:
    """Genera una cadena hexadecimal aleatoria"""
    return ''.join(random.choices('0123456789abcdef', k=length))


def generate_random_numeric(length: int = 19) -> str:
    """Genera una cadena numérica aleatoria"""
    return ''.join(random.choices('0123456789', k=length))


def random_choice_weighted(choices: list, weights: list):
    """Selección aleatoria con pesos"""
    return random.choices(choices, weights=weights, k=1)[0]


# ============================================================================
# FUNCIONES DE FORMATO Y DISPLAY
# ============================================================================

def format_number(num: int) -> str:
    """Formatea número con separadores de miles"""
    return f"{num:,}"


def print_banner():
    """Imprime el banner del bot"""
    banner = f"""
{Fore.CYAN}╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║              {Fore.RED}TIKTOK VIEWBOT v1.0{Fore.CYAN}                        ║
║                                                           ║
║          {Fore.YELLOW}⚡ Bot de visualizaciones para TikTok ⚡{Fore.CYAN}        ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


def print_config_summary():
    """Imprime un resumen de la configuración actual"""
    from config import (
        VIEWS_PER_DAY, THREADS, TARGET_VIDEO_URL,
        REQUESTS_PER_PROXY_BEFORE_ROTATION, SLEEP_MIN, SLEEP_MAX
    )
    
    print(f"\n{Fore.YELLOW}📋 CONFIGURACIÓN:{Style.RESET_ALL}")
    print(f"   • Views objetivo por día: {Fore.GREEN}{format_number(VIEWS_PER_DAY)}{Style.RESET_ALL}")
    print(f"   • Threads concurrentes: {Fore.GREEN}{THREADS}{Style.RESET_ALL}")
    print(f"   • Video objetivo: {Fore.CYAN}{TARGET_VIDEO_URL}{Style.RESET_ALL}")
    print(f"   • Rotación de proxy cada: {Fore.GREEN}{REQUESTS_PER_PROXY_BEFORE_ROTATION}{Style.RESET_ALL} requests")
    print(f"   • Delay entre requests: {Fore.GREEN}{SLEEP_MIN}s - {SLEEP_MAX}s{Style.RESET_ALL}\n")


# ============================================================================
# FUNCIONES DE VALIDACIÓN
# ============================================================================

def validate_proxy_format(proxy: str) -> bool:
    """
    Valida el formato de un proxy
    Formato esperado: protocolo://usuario:contraseña@ip:puerto
    """
    pattern = r'^(https?|socks5)://([^:]+:[^@]+@)?[\w\.\-]+:\d+$'
    return bool(re.match(pattern, proxy.strip()))


def file_exists(filepath: str) -> bool:
    """Verifica si un archivo existe"""
    import os
    return os.path.exists(filepath)


# ============================================================================
# FUNCIONES DE MEDICIÓN DE RENDIMIENTO
# ============================================================================

class Timer:
    """Clase simple para medir tiempos de ejecución"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
    
    def start(self):
        """Inicia el cronómetro"""
        self.start_time = time.time()
    
    def stop(self):
        """Detiene el cronómetro"""
        self.end_time = time.time()
    
    def elapsed(self) -> float:
        """Retorna el tiempo transcurrido en segundos"""
        if self.start_time is None:
            return 0.0
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time
    
    def elapsed_ms(self) -> int:
        """Retorna el tiempo transcurrido en milisegundos"""
        return int(self.elapsed() * 1000)


# ============================================================================
# FUNCIONES DE RATE LIMITING
# ============================================================================

def calculate_delay_for_rate(requests_per_hour: int) -> float:
    """
    Calcula el delay necesario entre requests para mantener una tasa específica
    """
    if requests_per_hour <= 0:
        return 1.0
    return 3600.0 / requests_per_hour


def should_throttle(current_rate: float, target_rate: float) -> bool:
    """
    Determina si se debe aplicar throttling basado en la tasa actual
    """
    return current_rate > target_rate * 1.1  # 10% de margen
