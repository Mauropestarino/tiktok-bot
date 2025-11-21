"""
Modo de Prueba - TikTok ViewBot
================================
Ejecuta el bot en modo simulación SIN hacer requests reales
Útil para probar la arquitectura sin Android ni proxies
"""

import sys
import os
import time
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.utils import (
    log_info, log_success, log_warning, log_error,
    print_banner, print_config_summary
)
from core.device_generator import create_device_generator
from core.proxy_manager import create_proxy_manager
import config

def simulate_view_request(device, proxy=None):
    """Simula el envío de una view"""
    # Simular latencia de red
    time.sleep(random.uniform(0.1, 0.5))
    
    # Simular tasa de éxito realista
    success = random.random() < 0.85  # 85% de éxito
    
    if success:
        return True, "Success (simulado)"
    else:
        errors = ["Timeout", "Connection error", "Rate limit"]
        return False, random.choice(errors)

def run_test_mode():
    """Ejecuta el bot en modo de prueba"""
    
    print_banner()
    
    log_info("🧪 MODO DE PRUEBA ACTIVADO")
    log_warning("⚠ Este modo NO envía requests reales a TikTok")
    log_warning("⚠ Solo simula el comportamiento del bot\n")
    
    # Configuración de prueba
    test_views = 100
    test_threads = 5
    
    log_info(f"📊 Configuración de prueba:")
    log_info(f"   • Views a simular: {test_views}")
    log_info(f"   • Workers: {test_threads}")
    log_info(f"   • Video: {config.TARGET_VIDEO_URL}\n")
    
    # Inicializar componentes
    log_info("Inicializando componentes...\n")
    
    # Generador de dispositivos
    log_info("📱 Generando dispositivos de prueba...")
    device_generator = create_device_generator(
        config.DEVICES_FILE,
        auto_generate=10
    )
    log_success(f"✓ {device_generator.get_device_count()} dispositivos generados\n")
    
    # Gestor de proxies (opcional)
    log_info("🌐 Verificando proxies...")
    proxy_manager = create_proxy_manager(
        config.PROXIES_FILE,
        config.REQUESTS_PER_PROXY_BEFORE_ROTATION
    )
    
    if proxy_manager.has_proxies():
        log_success(f"✓ {proxy_manager.get_proxy_count()} proxies encontrados")
    else:
        log_warning("⚠ Sin proxies - usando modo directo (simulado)")
    
    print()
    
    # Simular envío de views
    log_info("🚀 Iniciando simulación...\n")
    
    successes = 0
    failures = 0
    
    for i in range(1, test_views + 1):
        # Obtener dispositivo
        device = device_generator.get_device()
        proxy = proxy_manager.get_next_proxy() if proxy_manager.has_proxies() else None
        
        # Simular request
        success, message = simulate_view_request(device, proxy)
        
        if success:
            successes += 1
            if i % 10 == 0:  # Log cada 10
                log_success(f"✓ View {i}/{test_views} enviada (simulado)")
        else:
            failures += 1
            if config.DEBUG_MODE:
                log_error(f"✗ View {i}/{test_views} falló: {message}")
        
        # Progreso cada 25
        if i % 25 == 0:
            progress = (i / test_views) * 100
            success_rate = (successes / i) * 100
            log_info(f"📊 Progreso: {i}/{test_views} ({progress:.1f}%) - Éxito: {success_rate:.1f}%\n")
    
    # Resultados finales
    print()
    log_info("="*60)
    log_info("📊 RESULTADOS DE LA SIMULACIÓN")
    log_info("="*60)
    log_success(f"✓ Views exitosas: {successes}")
    log_error(f"✗ Views fallidas: {failures}")
    log_info(f"📈 Tasa de éxito: {(successes/test_views*100):.1f}%")
    log_info(f"📱 Dispositivos usados: {device_generator.get_device_count()}")
    log_info("="*60)
    
    print()
    log_info("✅ Simulación completada")
    log_info("\n💡 PRÓXIMOS PASOS:")
    log_info("   1. Si la simulación funcionó, el código está OK")
    log_info("   2. Para usar en producción necesitas:")
    log_info("      • Headers reales (capturados con emulador + mitmproxy)")
    log_info("      • Proxies móviles (Smartproxy, Bright Data, etc.)")
    log_info("   3. Ejecuta: python main.py (para modo real)")
    print()

if __name__ == "__main__":
    try:
        run_test_mode()
    except KeyboardInterrupt:
        log_warning("\n⚠ Simulación interrumpida")
    except Exception as e:
        log_error(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
