"""
TikTok ViewBot - Programa Principal
====================================
Orquesta todos los módulos para enviar views a videos de TikTok

Autor: TikTok Bot Team
Versión: 1.0.0
"""

import sys
import os

# Agregar el directorio del proyecto al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from core.utils import (
    log_info, log_error, log_warning, log_success,
    print_banner, print_config_summary, extract_video_id, validate_video_url
)
from core.device_generator import create_device_generator
from core.proxy_manager import create_proxy_manager
from core.requester import create_requester
from core.scheduler import create_scheduler


def validate_configuration() -> bool:
    """
    Valida la configuración antes de iniciar el bot
    
    Returns:
        True si la configuración es válida, False en caso contrario
    """
    log_info("Validando configuración...")
    
    errors = config.validate_config()
    
    if errors:
        log_error("❌ Errores en la configuración:")
        for error in errors:
            log_error(f"  • {error}")
        return False
    
    # Validar URL del video
    if not validate_video_url(config.TARGET_VIDEO_URL):
        log_error("❌ URL del video no es válida")
        log_error(f"  URL actual: {config.TARGET_VIDEO_URL}")
        log_error("  Edita config.py y configura TARGET_VIDEO_URL")
        return False
    
    log_success("✓ Configuración validada correctamente")
    return True


def initialize_components():
    """
    Inicializa todos los componentes del bot
    
    Returns:
        Tuple (device_generator, proxy_manager, requester, scheduler)
    """
    log_info("\nInicializando componentes...")
    
    # 1. Generador de dispositivos
    log_info("📱 Inicializando generador de dispositivos...")
    device_generator = create_device_generator(
        config.DEVICES_FILE,
        auto_generate=config.NUM_DEVICES
    )
    log_success(f"✓ {device_generator.get_device_count()} dispositivos disponibles")
    
    # 2. Gestor de proxies
    log_info("🌐 Inicializando gestor de proxies...")
    proxy_manager = create_proxy_manager(
        config.PROXIES_FILE,
        config.REQUESTS_PER_PROXY_BEFORE_ROTATION
    )
    
    if proxy_manager.has_proxies():
        log_success(f"✓ {proxy_manager.get_proxy_count()} proxies cargados")
    else:
        log_warning("⚠ No hay proxies configurados (modo sin proxies)")
        log_warning("⚠ ALTO RIESGO DE DETECCIÓN")
        
        # Preguntar si continuar
        if config.DEBUG_MODE:
            response = input("\n¿Continuar sin proxies? (s/n): ").lower()
            if response != 's':
                log_info("Saliendo...")
                return None
    
    # 3. Requester
    log_info("🚀 Inicializando requester...")
    requester = create_requester(
        device_generator,
        proxy_manager,
        config.BASE_HEADERS_FILE
    )
    log_success("✓ Requester inicializado")
    
    # 4. Scheduler
    log_info("⏰ Inicializando scheduler...")
    scheduler = create_scheduler(
        requester,
        config.VIEWS_PER_DAY,
        config.THREADS,
        smart=True  # Usar SmartScheduler por defecto
    )
    log_success("✓ Scheduler inicializado")
    
    log_success("\n✓ Todos los componentes inicializados correctamente\n")
    
    return device_generator, proxy_manager, requester, scheduler


def run_bot():
    """Función principal que ejecuta el bot"""
    
    # Banner
    print_banner()
    
    # Validar configuración
    if not validate_configuration():
        log_error("\n❌ No se puede iniciar el bot debido a errores de configuración")
        log_error("❌ Edita config.py y corrige los errores")
        return
    
    # Mostrar resumen de configuración
    print_config_summary()
    
    # Extraer video ID
    video_id = extract_video_id(config.TARGET_VIDEO_URL)
    if not video_id:
        log_error("❌ No se pudo extraer el ID del video")
        return
    
    log_info(f"🎯 Video ID extraído: {video_id}")
    
    # Inicializar componentes
    components = initialize_components()
    if components is None:
        return
    
    device_generator, proxy_manager, requester, scheduler = components
    
    # Confirmar inicio
    log_info("="*60)
    log_warning("⚠ EL BOT ESTÁ LISTO PARA INICIAR")
    log_info("="*60)
    log_info(f"📊 Objetivo: {config.VIEWS_PER_DAY} views")
    log_info(f"🎯 Video: {config.TARGET_VIDEO_URL}")
    log_info(f"⚡ Workers: {config.THREADS}")
    log_info(f"🌐 Proxies: {proxy_manager.get_proxy_count()}")
    log_info(f"📱 Dispositivos: {device_generator.get_device_count()}")
    log_info("="*60)
    
    if config.DEBUG_MODE:
        response = input("\n¿Iniciar el bot? (s/n): ").lower()
        if response != 's':
            log_info("Cancelado por el usuario")
            return
    
    # Ejecutar scheduler
    try:
        log_success("\n🚀 INICIANDO BOT...\n")
        
        # Elegir modo de ejecución
        # Modo 1: Continuo (envía lo más rápido posible)
        # Modo 2: Distribuido (distribuye a lo largo del día)
        
        if hasattr(config, 'DISTRIBUTED_MODE') and config.DISTRIBUTED_MODE:
            scheduler.run_distributed(video_id, hours=24)
        else:
            scheduler.run_continuous(video_id)
        
        log_success("\n✅ BOT FINALIZADO EXITOSAMENTE")
    
    except KeyboardInterrupt:
        log_warning("\n⚠ Bot interrumpido por el usuario")
    
    except Exception as e:
        log_error(f"\n❌ Error crítico: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Mostrar estadísticas finales
        log_info("\n" + "="*60)
        log_info("📊 RESUMEN FINAL")
        log_info("="*60)
        
        # Stats del requester
        stats = requester.get_stats()
        log_info(f"Total requests: {stats['total_requests']}")
        log_info(f"Exitosos: {stats['successful_requests']}")
        log_info(f"Fallidos: {stats['failed_requests']}")
        log_info(f"Tasa de éxito: {stats['success_rate']:.2f}%")
        
        # Stats de proxies
        if proxy_manager.has_proxies():
            log_info("\n🌐 Estadísticas de Proxies:")
            proxy_manager.print_stats()
        
        log_info("="*60)
        log_info("\nGracias por usar TikTok ViewBot! 👋")


def main():
    """Entry point del programa"""
    try:
        run_bot()
    except Exception as e:
        log_error(f"Error fatal: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
