"""
Script para validar headers capturados
=======================================
Verifica que los headers estén completos y sean válidos
"""

import json
import os
from colorama import Fore, Style, init
import config

init(autoreset=True)

def validate_headers():
    """Valida los headers base"""
    
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}🔍 VALIDADOR DE HEADERS - TikTok ViewBot")
    print(f"{Fore.CYAN}{'='*70}\n")
    
    # Verificar que el archivo existe
    if not os.path.exists(config.BASE_HEADERS_FILE):
        print(f"{Fore.RED}❌ Archivo no encontrado: {config.BASE_HEADERS_FILE}")
        return
    
    # Cargar headers
    try:
        with open(config.BASE_HEADERS_FILE, 'r', encoding='utf-8') as f:
            headers = json.load(f)
    except json.JSONDecodeError as e:
        print(f"{Fore.RED}❌ Error al parsear JSON: {e}")
        return
    except Exception as e:
        print(f"{Fore.RED}❌ Error al leer archivo: {e}")
        return
    
    # Headers requeridos
    required_headers = [
        'sdk-version',
        'x-ss-stub',
        'accept-encoding',
        'passport-sdk-version',
        'x-tt-token',
        'x-vc-bdturing-sdk-version',
        'content-type',
        'x-tt-dm-status',
        'host',
        'connection'
    ]
    
    # Headers que NO deben estar (se generan dinámicamente)
    dynamic_headers = ['x-gorgon', 'x-khronos', 'x-argus']
    
    # Headers opcionales pero útiles
    optional_headers = ['x-ss-req-ticket', 'user-agent']
    
    print(f"{Fore.CYAN}📋 Verificando headers...\n")
    
    # Verificar headers requeridos
    missing = []
    placeholder = []
    valid = []
    
    for header in required_headers:
        if header not in headers:
            missing.append(header)
        else:
            value = str(headers[header])
            # Verificar si es placeholder
            if any(x in value.upper() for x in ['REPLACE', 'DYNAMIC', 'REAL', 'AQUI', 'TOKEN']):
                placeholder.append((header, value))
            else:
                valid.append(header)
    
    # Mostrar resultados
    if valid:
        print(f"{Fore.GREEN}✓ Headers válidos encontrados:")
        for h in valid:
            print(f"  {Fore.WHITE}• {h}")
        print()
    
    if placeholder:
        print(f"{Fore.YELLOW}⚠ Headers con valores placeholder (DEBES REEMPLAZARLOS):")
        for h, v in placeholder:
            print(f"  {Fore.YELLOW}• {h}: {v[:50]}...")
        print()
    
    if missing:
        print(f"{Fore.RED}✗ Headers faltantes:")
        for h in missing:
            print(f"  {Fore.RED}• {h}")
        print()
    
    # Verificar headers dinámicos
    dynamic_found = [h for h in dynamic_headers if h in headers]
    if dynamic_found:
        print(f"{Fore.YELLOW}⚠ Headers dinámicos encontrados (se sobrescribirán):")
        for h in dynamic_found:
            print(f"  {Fore.YELLOW}• {h} - Este header se genera automáticamente")
        print()
    
    # Verificar opcionales
    optional_found = [h for h in optional_headers if h in headers]
    if optional_found:
        print(f"{Fore.CYAN}ℹ Headers opcionales encontrados:")
        for h in optional_found:
            print(f"  {Fore.CYAN}• {h}")
        print()
    
    # Resumen
    print(f"{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}📊 RESUMEN")
    print(f"{Fore.CYAN}{'='*70}")
    
    total_required = len(required_headers)
    total_valid = len(valid)
    total_placeholder = len(placeholder)
    total_missing = len(missing)
    
    print(f"{Fore.GREEN}✓ Headers válidos: {total_valid}/{total_required}")
    print(f"{Fore.YELLOW}⚠ Headers placeholder: {total_placeholder}/{total_required}")
    print(f"{Fore.RED}✗ Headers faltantes: {total_missing}/{total_required}")
    
    success_rate = (total_valid / total_required) * 100
    print(f"{Fore.CYAN}📈 Tasa de completitud: {success_rate:.1f}%")
    print(f"{Fore.CYAN}{'='*70}\n")
    
    # Recomendaciones
    if total_placeholder > 0 or total_missing > 0:
        print(f"{Fore.YELLOW}🔧 ACCIÓN REQUERIDA:")
        print(f"{Fore.YELLOW}  1. Captura headers reales usando mitmproxy o Charles Proxy")
        print(f"{Fore.YELLOW}  2. Configura tu Android para usar el proxy")
        print(f"{Fore.YELLOW}  3. Abre TikTok y reproduce un video")
        print(f"{Fore.YELLOW}  4. Copia los headers de la petición a api*.tiktokv.com")
        print(f"{Fore.YELLOW}  5. Pega los valores reales en {config.BASE_HEADERS_FILE}")
        print(f"{Fore.YELLOW}\n  Ver README.md para instrucciones detalladas\n")
    else:
        print(f"{Fore.GREEN}✓ Los headers parecen estar completos!")
        print(f"{Fore.GREEN}✓ Puedes ejecutar el bot con: python main.py\n")

if __name__ == "__main__":
    validate_headers()
