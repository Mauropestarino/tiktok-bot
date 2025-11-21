"""
Script para probar proxies antes de usar el bot
================================================
Valida que los proxies funcionen correctamente
"""

import requests
import time
from colorama import Fore, Style, init
from core.proxy_manager import ProxyManager
import config

init(autoreset=True)

def test_single_proxy(proxy: str, timeout: int = 10) -> dict:
    """
    Prueba un proxy individual
    
    Returns:
        dict con resultados del test
    """
    result = {
        'proxy': proxy,
        'works': False,
        'latency': None,
        'ip': None,
        'error': None
    }
    
    try:
        proxies = {
            'http': proxy,
            'https': proxy
        }
        
        start = time.time()
        response = requests.get(
            'http://httpbin.org/ip',
            proxies=proxies,
            timeout=timeout
        )
        latency = (time.time() - start) * 1000
        
        if response.status_code == 200:
            result['works'] = True
            result['latency'] = latency
            result['ip'] = response.json().get('origin', 'Unknown')
        
    except requests.exceptions.ProxyError:
        result['error'] = 'Proxy error - credenciales incorrectas o proxy caído'
    except requests.exceptions.Timeout:
        result['error'] = f'Timeout después de {timeout}s'
    except requests.exceptions.ConnectionError:
        result['error'] = 'Connection error - proxy no accesible'
    except Exception as e:
        result['error'] = str(e)
    
    return result

def test_all_proxies():
    """Prueba todos los proxies del archivo"""
    
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}🧪 TEST DE PROXIES - TikTok ViewBot")
    print(f"{Fore.CYAN}{'='*70}\n")
    
    # Cargar proxies
    proxy_manager = ProxyManager(config.PROXIES_FILE, 10)
    
    if not proxy_manager.has_proxies():
        print(f"{Fore.RED}❌ No se encontraron proxies en {config.PROXIES_FILE}")
        print(f"{Fore.YELLOW}⚠ Agrega proxies al archivo antes de continuar")
        return
    
    proxies = proxy_manager.proxies
    print(f"{Fore.GREEN}✓ Encontrados {len(proxies)} proxies para probar\n")
    
    # Probar cada proxy
    working = 0
    failed = 0
    
    for i, proxy in enumerate(proxies, 1):
        print(f"{Fore.CYAN}[{i}/{len(proxies)}] Probando proxy...", end=' ')
        
        result = test_single_proxy(proxy)
        
        if result['works']:
            working += 1
            print(f"{Fore.GREEN}✓ OK")
            print(f"  {Fore.WHITE}IP: {result['ip']}")
            print(f"  {Fore.WHITE}Latencia: {result['latency']:.0f}ms")
        else:
            failed += 1
            print(f"{Fore.RED}✗ FALLO")
            print(f"  {Fore.RED}Error: {result['error']}")
        
        print()
    
    # Resumen
    print(f"{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}📊 RESUMEN")
    print(f"{Fore.CYAN}{'='*70}")
    print(f"{Fore.GREEN}✓ Proxies funcionando: {working}")
    print(f"{Fore.RED}✗ Proxies fallidos: {failed}")
    print(f"{Fore.YELLOW}📈 Tasa de éxito: {(working/len(proxies)*100):.1f}%")
    print(f"{Fore.CYAN}{'='*70}\n")
    
    if working == 0:
        print(f"{Fore.RED}❌ NINGÚN proxy funciona. Revisa:")
        print(f"{Fore.YELLOW}  • Formato: http://user:pass@ip:port")
        print(f"{Fore.YELLOW}  • Credenciales correctas")
        print(f"{Fore.YELLOW}  • Servicio de proxies activo")
    elif working < len(proxies):
        print(f"{Fore.YELLOW}⚠ Algunos proxies fallan. Considera:")
        print(f"{Fore.YELLOW}  • Remover proxies fallidos de {config.PROXIES_FILE}")
        print(f"{Fore.YELLOW}  • Contactar al proveedor de proxies")

if __name__ == "__main__":
    test_all_proxies()
