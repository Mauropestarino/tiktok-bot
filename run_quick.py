"""
Ejecutor Rápido - TikTok ViewBot
=================================
Ejecuta el bot sin confirmaciones (útil para pruebas)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from core.utils import (
    log_info, log_error, log_warning, log_success,
    print_banner, extract_video_id
)
from core.device_generator import create_device_generator
from core.proxy_manager import create_proxy_manager
from core.requester import create_requester
from core.scheduler import create_scheduler

def run_bot_direct():
    """Ejecuta el bot directamente sin confirmaciones"""
    
    print_banner()
    
    # Extraer video ID
    video_id = extract_video_id(config.TARGET_VIDEO_URL)
    if not video_id:
        log_error("❌ No se pudo extraer el ID del video")
        return
    
    log_info(f"🎯 Video ID: {video_id}")
    log_info(f"📊 Meta: {config.VIEWS_PER_DAY} views")
    log_info(f"⚡ Workers: {config.THREADS}\n")
    
    # Inicializar componentes
    device_generator = create_device_generator(config.DEVICES_FILE, config.NUM_DEVICES)
    proxy_manager = create_proxy_manager(config.PROXIES_FILE, config.REQUESTS_PER_PROXY_BEFORE_ROTATION)
    requester = create_requester(device_generator, proxy_manager, config.BASE_HEADERS_FILE)
    scheduler = create_scheduler(requester, config.VIEWS_PER_DAY, config.THREADS, smart=True)
    
    log_success("✓ Componentes inicializados\n")
    log_success("🚀 INICIANDO BOT...\n")
    
    try:
        # Ejecutar scheduler
        scheduler.run_continuous(video_id)
        log_success("\n✅ BOT FINALIZADO")
    
    except KeyboardInterrupt:
        log_warning("\n⚠ Interrumpido por el usuario (Ctrl+C)")
    
    except Exception as e:
        log_error(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Stats finales
        stats = requester.get_stats()
        log_info("\n" + "="*60)
        log_info(f"Total views enviadas: {stats['successful_requests']}")
        log_info(f"Tasa de éxito: {stats['success_rate']:.2f}%")
        log_info("="*60 + "\n")

if __name__ == "__main__":
    run_bot_direct()
