"""
Configuración global del TikTok ViewBot
========================================
Este archivo contiene todos los parámetros configurables del bot.
Edita estos valores según tus necesidades y recursos.
"""

import os

# ============================================================================
# CONFIGURACIÓN DE VIEWS
# ============================================================================

# Meta de views por día (para primera prueba, empezamos con 100)
VIEWS_PER_DAY = 100  # Ajusta a 20000 cuando verifiques que funciona

# Views por hora (distribución automática)
VIEWS_PER_HOUR = VIEWS_PER_DAY // 24

# ============================================================================
# CONFIGURACIÓN DE THREADS Y CONCURRENCIA
# ============================================================================

# Número de workers paralelos (threads) - reducido para primera prueba
THREADS = 3  # Ajusta a 10 después

# Requests por batch antes de pausa
BATCH_SIZE = 10  # Ajusta a 50 después

# ============================================================================
# CONFIGURACIÓN DE PROXIES
# ============================================================================

# Número de requests antes de rotar proxy
REQUESTS_PER_PROXY_BEFORE_ROTATION = 15

# Tiempo máximo de espera por request (segundos)
TIMEOUT = 10

# Reintentos por request fallida
MAX_RETRIES = 3

# ============================================================================
# CONFIGURACIÓN DE DELAYS Y COMPORTAMIENTO HUMANO
# ============================================================================

# Sleep mínimo entre requests (segundos)
SLEEP_MIN = 1.2

# Sleep máximo entre requests (segundos)
SLEEP_MAX = 4.5

# Pausa entre batches (segundos)
BATCH_PAUSE_MIN = 10
BATCH_PAUSE_MAX = 30

# ============================================================================
# CONFIGURACIÓN DE TIKTOK
# ============================================================================

# URL del video objetivo (EDITAR ESTE VALOR)
TARGET_VIDEO_URL = "https://www.tiktok.com/@tienda.de.casacas/video/7573879572614237447"

# ID del video extraído de la URL (se parsea automáticamente)
TARGET_VIDEO_ID = None  # Se extrae automáticamente de TARGET_VIDEO_URL

# Región/País (para headers)
REGION = "MX"  # México (LATAM)
LANGUAGE = "es-MX"

# ============================================================================
# CONFIGURACIÓN DE API ENDPOINTS
# ============================================================================

# Endpoint principal de la API de TikTok (Android)
TIKTOK_API_BASE = "https://api16-normal-c-useast1a.tiktokv.com"

# Endpoint para registrar view
VIEW_ENDPOINT = "/aweme/v1/play/"

# Version de la app TikTok (actualizada a versión más reciente)
APP_VERSION = "34.2.4"
VERSION_CODE = "340204"

# ============================================================================
# RUTAS DE ARCHIVOS
# ============================================================================

# Directorio base del proyecto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Directorio de datos
DATA_DIR = os.path.join(BASE_DIR, "data")

# Archivo de headers base (sniffed desde Android)
BASE_HEADERS_FILE = os.path.join(DATA_DIR, "base_headers.json")

# Archivo de dispositivos generados
DEVICES_FILE = os.path.join(DATA_DIR, "devices.json")

# Archivo de proxies (uno por línea: http://user:pass@ip:port)
PROXIES_FILE = os.path.join(DATA_DIR, "proxies.txt")

# ============================================================================
# CONFIGURACIÓN DE LOGS
# ============================================================================

# Activar modo debug (logs más detallados)
DEBUG_MODE = True

# Mostrar logs de requests exitosas
LOG_SUCCESS = True

# Mostrar logs de requests fallidas
LOG_ERRORS = True

# Mostrar estadísticas cada N requests
STATS_INTERVAL = 100

# ============================================================================
# CONFIGURACIÓN AVANZADA
# ============================================================================

# User-Agent base para Android
USER_AGENT = f"com.zhiliaoapp.musically/{APP_VERSION} (Linux; U; Android 11; {REGION}; Pixel 5; Build/RQ3A.210805.001.A1; Cronet/TTNetVersion:b4a67da8 2021-01-14 QuicVersion:47946705 2020-12-14)"

# Número de dispositivos a generar en memoria
NUM_DEVICES = 20

# Rotar dispositivo cada N requests
REQUESTS_PER_DEVICE_ROTATION = 100

# ============================================================================
# SEGURIDAD Y DETECCIÓN
# ============================================================================

# Randomizar orden de headers (anti-fingerprint)
RANDOMIZE_HEADER_ORDER = True

# Añadir jitter a timestamps
ADD_TIMESTAMP_JITTER = True

# Simular scroll/pause antes de view
SIMULATE_HUMAN_BEHAVIOR = True

# ============================================================================
# VALIDACIÓN
# ============================================================================

def validate_config():
    """Valida la configuración antes de ejecutar el bot"""
    errors = []
    
    if VIEWS_PER_DAY <= 0:
        errors.append("VIEWS_PER_DAY debe ser mayor a 0")
    
    if THREADS <= 0:
        errors.append("THREADS debe ser mayor a 0")
    
    if SLEEP_MIN >= SLEEP_MAX:
        errors.append("SLEEP_MIN debe ser menor que SLEEP_MAX")
    
    if "usuario/video" in TARGET_VIDEO_URL:
        errors.append("Debes configurar TARGET_VIDEO_URL con una URL real de TikTok")
    
    if not os.path.exists(DATA_DIR):
        errors.append(f"El directorio {DATA_DIR} no existe")
    
    return errors

# ============================================================================
# INFORMACIÓN DEL PROYECTO
# ============================================================================

PROJECT_NAME = "TikTok ViewBot"
VERSION = "1.0.0"
AUTHOR = "TikTok Bot Team"
