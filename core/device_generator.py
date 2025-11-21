"""
Generador de perfiles de dispositivos Android
==============================================
Crea y gestiona identidades de dispositivos móviles para TikTok
"""

import json
import random
import os
from typing import Dict, List, Optional
from core.utils import log_info, log_error, log_debug, generate_random_numeric, generate_random_hex


class DeviceGenerator:
    """
    Genera y gestiona perfiles completos de dispositivos Android
    Incluye device_id, install_id, iid, openudid, y características del dispositivo
    """
    
    # Datos realistas de dispositivos Android populares
    DEVICE_BRANDS = {
        'Samsung': [
            'SM-G998B', 'SM-G991B', 'SM-G996B',  # Galaxy S21 series
            'SM-G973F', 'SM-G975F', 'SM-G977B',  # Galaxy S10 series
            'SM-N986B', 'SM-N981B',              # Galaxy Note 20
            'SM-A525F', 'SM-A725F',              # Galaxy A series
        ],
        'Xiaomi': [
            'Mi 11', 'Mi 11 Pro', 'Mi 11 Ultra',
            'Redmi Note 10 Pro', 'Redmi Note 11',
            'POCO F3', 'POCO X3 Pro',
            'Mi 10T Pro', 'Mi 10',
        ],
        'Google': [
            'Pixel 5', 'Pixel 4a', 'Pixel 6',
            'Pixel 5a', 'Pixel 4', 'Pixel 6 Pro',
        ],
        'OnePlus': [
            'OnePlus 9', 'OnePlus 9 Pro', 'OnePlus 8T',
            'OnePlus Nord', 'OnePlus 8 Pro',
        ],
        'Huawei': [
            'P40 Pro', 'P30 Pro', 'Mate 40 Pro',
            'Nova 7', 'P40 Lite',
        ],
        'Motorola': [
            'Moto G Power', 'Moto G Stylus',
            'Edge Plus', 'Moto G9 Plus',
        ],
    }
    
    ANDROID_VERSIONS = ['10', '11', '12', '13']
    
    BUILD_NUMBERS = [
        'RP1A.200720.012',
        'RQ3A.210805.001.A1',
        'SKQ1.211006.001',
        'TP1A.220624.014',
        'QKQ1.190825.002',
        'RKQ1.200826.002',
    ]
    
    def __init__(self, devices_file: str):
        """
        Inicializa el generador de dispositivos
        
        Args:
            devices_file: Ruta al archivo JSON de dispositivos
        """
        self.devices_file = devices_file
        self.devices: List[Dict] = []
        self.current_device_index = 0
        
        # Intentar cargar dispositivos existentes
        self._load_devices()
    
    def _load_devices(self) -> None:
        """Carga dispositivos desde el archivo JSON"""
        try:
            if os.path.exists(self.devices_file):
                with open(self.devices_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.devices = data.get('devices', [])
                    log_info(f"Cargados {len(self.devices)} dispositivos desde archivo")
            else:
                log_debug("Archivo de dispositivos no encontrado, se generarán nuevos")
        except Exception as e:
            log_error(f"Error cargando dispositivos: {e}")
            self.devices = []
    
    def _save_devices(self) -> None:
        """Guarda dispositivos en el archivo JSON"""
        try:
            os.makedirs(os.path.dirname(self.devices_file), exist_ok=True)
            
            data = {
                "_comment": "Dispositivos Android generados automáticamente",
                "devices": self.devices
            }
            
            with open(self.devices_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            log_debug(f"Guardados {len(self.devices)} dispositivos en archivo")
        except Exception as e:
            log_error(f"Error guardando dispositivos: {e}")
    
    def generate_device_id(self) -> str:
        """
        Genera un device_id válido para TikTok
        Formato: 19 dígitos numéricos comenzando con 7
        """
        return '7' + generate_random_numeric(18)
    
    def generate_install_id(self) -> str:
        """
        Genera un install_id válido para TikTok
        Formato: 19 dígitos numéricos comenzando con 7
        """
        return '7' + generate_random_numeric(18)
    
    def generate_iid(self) -> str:
        """
        Genera un iid (instance ID) válido para TikTok
        Formato: 19 dígitos numéricos comenzando con 7
        """
        return '7' + generate_random_numeric(18)
    
    def generate_openudid(self) -> str:
        """
        Genera un openudid (Open Unique Device Identifier)
        Formato: 16 caracteres hexadecimales
        """
        return generate_random_hex(16)
    
    def generate_cdid(self) -> str:
        """
        Genera un cdid (Client Device ID)
        Formato: UUID-like string
        """
        return f"{generate_random_hex(8)}-{generate_random_hex(4)}-{generate_random_hex(4)}-{generate_random_hex(4)}-{generate_random_hex(12)}"
    
    def select_random_device_model(self) -> Dict[str, str]:
        """
        Selecciona un modelo de dispositivo Android aleatorio
        
        Returns:
            Dict con brand, model, android_version, build_number
        """
        brand = random.choice(list(self.DEVICE_BRANDS.keys()))
        model = random.choice(self.DEVICE_BRANDS[brand])
        android_version = random.choice(self.ANDROID_VERSIONS)
        build_number = random.choice(self.BUILD_NUMBERS)
        
        return {
            'device_brand': brand,
            'device_model': model,
            'android_version': android_version,
            'build_number': build_number,
        }
    
    def generate_device(self) -> Dict:
        """
        Genera un perfil completo de dispositivo Android
        
        Returns:
            Dict con todos los parámetros del dispositivo
        """
        device_info = self.select_random_device_model()
        
        device = {
            'device_id': self.generate_device_id(),
            'install_id': self.generate_install_id(),
            'iid': self.generate_iid(),
            'openudid': self.generate_openudid(),
            'cdid': self.generate_cdid(),
            'device_brand': device_info['device_brand'],
            'device_model': device_info['device_model'],
            'android_version': device_info['android_version'],
            'build_number': device_info['build_number'],
            'device_type': device_info['device_model'].replace(' ', '_'),
            'resolution': self._get_random_resolution(),
            'dpi': self._get_random_dpi(),
            'cpu': self._get_random_cpu(),
            'memory': self._get_random_memory(),
        }
        
        log_debug(f"Generado dispositivo: {device['device_brand']} {device['device_model']}")
        return device
    
    def _get_random_resolution(self) -> str:
        """Retorna una resolución de pantalla aleatoria"""
        resolutions = ['1080x2400', '1080x2340', '1440x3200', '1080x2160', '720x1600']
        return random.choice(resolutions)
    
    def _get_random_dpi(self) -> int:
        """Retorna un DPI aleatorio"""
        return random.choice([320, 420, 480, 560, 640])
    
    def _get_random_cpu(self) -> str:
        """Retorna una CPU aleatoria"""
        cpus = ['Snapdragon 888', 'Snapdragon 865', 'Exynos 2100', 'Kirin 9000', 'Dimensity 1200']
        return random.choice(cpus)
    
    def _get_random_memory(self) -> str:
        """Retorna memoria RAM aleatoria"""
        return random.choice(['6GB', '8GB', '12GB', '16GB'])
    
    def generate_multiple_devices(self, count: int) -> List[Dict]:
        """
        Genera múltiples dispositivos únicos
        
        Args:
            count: Número de dispositivos a generar
        
        Returns:
            Lista de dispositivos generados
        """
        log_info(f"Generando {count} dispositivos únicos...")
        
        new_devices = []
        for i in range(count):
            device = self.generate_device()
            new_devices.append(device)
        
        self.devices.extend(new_devices)
        self._save_devices()
        
        log_info(f"✓ {count} dispositivos generados y guardados")
        return new_devices
    
    def get_device(self, index: Optional[int] = None) -> Dict:
        """
        Obtiene un dispositivo por índice o el siguiente en rotación
        
        Args:
            index: Índice específico del dispositivo (None = rotación automática)
        
        Returns:
            Perfil del dispositivo
        """
        if not self.devices:
            log_error("No hay dispositivos disponibles, generando uno nuevo...")
            return self.generate_device()
        
        if index is not None:
            return self.devices[index % len(self.devices)]
        
        # Rotación automática
        device = self.devices[self.current_device_index]
        self.current_device_index = (self.current_device_index + 1) % len(self.devices)
        return device
    
    def get_random_device(self) -> Dict:
        """Obtiene un dispositivo aleatorio de la lista"""
        if not self.devices:
            return self.generate_device()
        return random.choice(self.devices)
    
    def refresh_devices(self, count: int) -> None:
        """
        Regenera todos los dispositivos (útil si fueron baneados)
        
        Args:
            count: Número de nuevos dispositivos a generar
        """
        log_info("Refrescando pool de dispositivos...")
        self.devices = []
        self.generate_multiple_devices(count)
    
    def get_device_count(self) -> int:
        """Retorna el número de dispositivos disponibles"""
        return len(self.devices)
    
    def build_device_params(self, device: Dict) -> Dict[str, str]:
        """
        Construye los parámetros de dispositivo para incluir en requests a TikTok
        
        Args:
            device: Perfil del dispositivo
        
        Returns:
            Dict de parámetros para query string o body
        """
        return {
            'device_id': device['device_id'],
            'iid': device['iid'],
            'install_id': device['install_id'],
            'openudid': device['openudid'],
            'cdid': device['cdid'],
            'device_type': device['device_type'],
            'device_brand': device['device_brand'],
            'os_version': device['android_version'],
            'resolution': device['resolution'],
            'dpi': str(device['dpi']),
        }


# ============================================================================
# FUNCIONES DE CONVENIENCIA
# ============================================================================

def create_device_generator(devices_file: str, auto_generate: int = 0) -> DeviceGenerator:
    """
    Crea un generador de dispositivos y opcionalmente genera dispositivos iniciales
    
    Args:
        devices_file: Ruta al archivo de dispositivos
        auto_generate: Número de dispositivos a generar si el archivo está vacío
    
    Returns:
        Instancia de DeviceGenerator
    """
    generator = DeviceGenerator(devices_file)
    
    if generator.get_device_count() == 0 and auto_generate > 0:
        log_info(f"No hay dispositivos guardados, generando {auto_generate} nuevos...")
        generator.generate_multiple_devices(auto_generate)
    
    return generator
