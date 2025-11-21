"""
Resumen de Configuración - TikTok ViewBot
=========================================
Estado actual del proyecto
"""

from colorama import Fore, Style, init
import config
from core.proxy_manager import ProxyManager
import os

init(autoreset=True)

def show_summary():
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}📊 RESUMEN DE CONFIGURACIÓN - TikTok ViewBot")
    print(f"{Fore.CYAN}{'='*70}\n")
    
    # Video objetivo
    print(f"{Fore.YELLOW}🎯 VIDEO OBJETIVO:")
    print(f"   URL: {Fore.WHITE}{config.TARGET_VIDEO_URL}")
    from core.utils import extract_video_id
    video_id = extract_video_id(config.TARGET_VIDEO_URL)
    print(f"   ID: {Fore.WHITE}{video_id}\n")
    
    # Configuración de views
    print(f"{Fore.YELLOW}📈 CONFIGURACIÓN DE VIEWS:")
    print(f"   Meta por día: {Fore.GREEN}{config.VIEWS_PER_DAY:,}")
    print(f"   Workers: {Fore.GREEN}{config.THREADS}")
    print(f"   Batch size: {Fore.GREEN}{config.BATCH_SIZE}\n")
    
    # Delays
    print(f"{Fore.YELLOW}⏱ DELAYS:")
    print(f"   Entre requests: {Fore.GREEN}{config.SLEEP_MIN}s - {config.SLEEP_MAX}s")
    print(f"   Entre batches: {Fore.GREEN}{config.BATCH_PAUSE_MIN}s - {config.BATCH_PAUSE_MAX}s\n")
    
    # Proxies
    print(f"{Fore.YELLOW}🌐 PROXIES:")
    proxy_manager = ProxyManager(config.PROXIES_FILE, 10)
    if proxy_manager.has_proxies():
        print(f"   Estado: {Fore.GREEN}✓ Configurados")
        print(f"   Cantidad: {Fore.GREEN}{proxy_manager.get_proxy_count()}")
        print(f"   Rotación cada: {Fore.GREEN}{config.REQUESTS_PER_PROXY_BEFORE_ROTATION} requests\n")
    else:
        print(f"   Estado: {Fore.RED}✗ No configurados\n")
    
    # Headers
    print(f"{Fore.YELLOW}📋 HEADERS:")
    if os.path.exists(config.BASE_HEADERS_FILE):
        print(f"   Estado: {Fore.GREEN}✓ Configurados")
        print(f"   Archivo: {Fore.WHITE}{config.BASE_HEADERS_FILE}\n")
    else:
        print(f"   Estado: {Fore.RED}✗ No encontrados\n")
    
    # Dispositivos
    print(f"{Fore.YELLOW}📱 DISPOSITIVOS:")
    print(f"   Cantidad a generar: {Fore.GREEN}{config.NUM_DEVICES}")
    print(f"   Rotación cada: {Fore.GREEN}{config.REQUESTS_PER_DEVICE_ROTATION} requests\n")
    
    # Modo
    print(f"{Fore.YELLOW}⚙️ MODO:")
    print(f"   Debug: {Fore.GREEN if config.DEBUG_MODE else Fore.RED}{'Activado' if config.DEBUG_MODE else 'Desactivado'}")
    print(f"   Región: {Fore.GREEN}{config.REGION}")
    print(f"   Idioma: {Fore.GREEN}{config.LANGUAGE}\n")
    
    print(f"{Fore.CYAN}{'='*70}\n")
    
    # Advertencias
    print(f"{Fore.YELLOW}⚠️ NOTAS IMPORTANTES:")
    print(f"{Fore.YELLOW}   1. Esta es una PRUEBA con 100 views")
    print(f"{Fore.YELLOW}   2. Los headers son de EJEMPLO (pueden no funcionar)")
    print(f"{Fore.YELLOW}   3. Si funciona, aumenta VIEWS_PER_DAY en config.py")
    print(f"{Fore.YELLOW}   4. Para mejor rendimiento, captura headers reales\n")
    
    # Estado general
    ready = (proxy_manager.has_proxies() and 
             os.path.exists(config.BASE_HEADERS_FILE) and
             video_id is not None)
    
    if ready:
        print(f"{Fore.GREEN}✅ EL BOT ESTÁ LISTO PARA EJECUTAR")
        print(f"{Fore.GREEN}   Ejecuta: {Fore.WHITE}python main.py\n")
    else:
        print(f"{Fore.RED}❌ FALTAN CONFIGURACIONES")
        if not proxy_manager.has_proxies():
            print(f"{Fore.RED}   • Configura proxies en data/proxies.txt")
        if not os.path.exists(config.BASE_HEADERS_FILE):
            print(f"{Fore.RED}   • Configura headers en data/base_headers.json")
        if video_id is None:
            print(f"{Fore.RED}   • Configura TARGET_VIDEO_URL en config.py")
        print()

if __name__ == "__main__":
    show_summary()
