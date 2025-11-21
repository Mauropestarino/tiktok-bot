"""
Requester - Motor de Requests a TikTok API
===========================================
Construye y envía requests a la API de TikTok simulando la app Android oficial
"""

import requests
import json
import time
import random
from typing import Dict, Optional, Tuple
from urllib.parse import urlencode, urlparse, parse_qs

from core.utils import (
    log_info, log_success, log_error, log_warning, log_debug,
    human_sleep, Timer, get_timestamp_seconds
)
from core.device_generator import DeviceGenerator
from core.proxy_manager import ProxyManager
from core.gorgon import GorgonGenerator
from core.argus import ArgusGenerator
from core.ladon import LadonGenerator
import config


class TikTokRequester:
    """
    Clase principal para enviar requests de view a TikTok
    Maneja construcción de headers, parámetros, proxies y reintentos
    """
    
    def __init__(
        self,
        device_generator: DeviceGenerator,
        proxy_manager: ProxyManager,
        base_headers: Dict
    ):
        """
        Inicializa el requester
        
        Args:
            device_generator: Generador de dispositivos
            proxy_manager: Gestor de proxies
            base_headers: Headers base sniffed desde Android
        """
        self.device_generator = device_generator
        self.proxy_manager = proxy_manager
        self.base_headers = base_headers
        self.gorgon_generator = GorgonGenerator()
        self.argus_generator = ArgusGenerator()
        self.ladon_generator = LadonGenerator()
        
        # Estadísticas
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        
        # Sesión de requests (reutiliza conexiones)
        self.session = requests.Session()
        
        # Dispositivo y proxy actual
        self.current_device = None
        self.current_proxy = None
        self.requests_with_current_device = 0
    
    def _build_query_params(self, video_id: str, device: Dict) -> Dict[str, str]:
        """
        Construye los parámetros de query string para la API
        INCLUYE TODOS LOS PARÁMETROS OBLIGATORIOS QUE TIKTOK REQUIERE
        
        Args:
            video_id: ID del video de TikTok
            device: Perfil del dispositivo
        
        Returns:
            Dict de parámetros (ordenado alfabéticamente para X-Gorgon)
        """
        timestamp = get_timestamp_seconds()
        rticket = timestamp * 1000
        
        # API level según versión de Android
        os_api_map = {'10': '29', '11': '30', '12': '31', '13': '33'}
        os_api = os_api_map.get(device['android_version'], '30')
        
        params = {
            # ========== IDs ÚNICOS DEL DISPOSITIVO (CRÍTICOS) ==========
            'device_id': device['device_id'],
            'iid': device['iid'],
            'install_id': device['install_id'],
            'openudid': device['openudid'],
            'cdid': device.get('cdid', device['device_id']),
            
            # ========== INFORMACIÓN DEL DISPOSITIVO ==========
            'device_type': device['device_type'],
            'device_brand': device['device_brand'].lower(),
            'device_platform': 'android',
            'os_api': os_api,
            'os_version': device['android_version'],
            'resolution': device['resolution'].replace('x', '*'),  # formato: 1080*2400
            'dpi': str(device['dpi']),
            
            # ========== INFORMACIÓN DE LA APP ==========
            'app_name': 'musical_ly',
            'version_name': config.APP_VERSION,
            'version_code': config.VERSION_CODE,
            'manifest_version_code': '2024010901',  # Debe coincidir con app real
            'build_number': config.APP_VERSION,
            'aid': '1233',  # Application ID (1233 = TikTok internacional)
            'channel': 'googleplay',
            'app_type': 'normal',
            'update_version_code': config.VERSION_CODE,
            
            # ========== LOCALIZACIÓN Y IDIOMA ==========
            'language': config.LANGUAGE.split('-')[0],  # 'es' de 'es-MX'
            'locale': config.LANGUAGE,  # 'es_MX'
            'region': config.REGION,  # 'MX'
            'sys_region': config.REGION,
            'app_language': config.LANGUAGE.split('-')[0],
            'timezone_name': 'America/Mexico_City',  # Debe coincidir con región
            'timezone_offset': '-21600',  # -6 horas en segundos
            
            # ========== RED Y OPERADOR ==========
            'ac': 'wifi',  # Tipo de conexión: wifi/mobile/4g/5g
            'ac2': 'wifi',
            'carrier_region': config.REGION,
            'mcc_mnc': '334020',  # Código de operador (334020 = Telcel México)
            
            # ========== TIMESTAMPS ==========
            'ts': str(timestamp),
            '_rticket': str(rticket),
            
            # ========== VIDEO ESPECÍFICO ==========
            'aweme_id': video_id,
            
            # ========== OTROS PARÁMETROS COMUNES ==========
            'ssmix': 'a',
            'pass-route': '1',
            'pass-region': '1',
            'is_my_cn': '0',
            'uoo': '0',
        }
        
        # CRÍTICO: Ordenar alfabéticamente para cálculo correcto de X-Gorgon
        return dict(sorted(params.items()))

    
    def _build_body(self, video_id: str, device: Dict) -> Tuple[Dict, str]:
        """Construye un body JSON que replica la telemetría de reproducción de la app"""
        timestamp_seconds = get_timestamp_seconds()
        timestamp_ms = int(time.time() * 1000)
        session_id = f"{device['device_id']}_{timestamp_ms}"
        playback_duration_ms = random.randint(11, 18) * 1000
        watch_time_ms = playback_duration_ms - random.randint(250, 750)
        os_api_map = {'10': 29, '11': 30, '12': 31, '13': 33}
        os_api = os_api_map.get(device['android_version'], 30)
        memory_value = device.get('memory', '8GB').lower().replace('gb', '').strip()
        try:
            memory_mb = int(float(memory_value) * 1024)
        except ValueError:
            memory_mb = 8192
        header_payload = {
            'aid': 1233,
            'app_id': 1233,
            'app_name': 'musical_ly',
            'manifest_version_code': '2024010901',
            'version_name': config.APP_VERSION,
            'version_code': config.VERSION_CODE,
            'update_version_code': config.VERSION_CODE,
            'channel': 'googleplay',
            'device_platform': 'android',
            'device_type': device['device_type'],
            'device_brand': device['device_brand'].lower(),
            'device_model': device['device_model'],
            'device_id': device['device_id'],
            'iid': device['iid'],
            'install_id': device['install_id'],
            'openudid': device['openudid'],
            'cdid': device['cdid'],
            'os_api': os_api,
            'os_version': device['android_version'],
            'os': 'Android',
            'cpu': device.get('cpu', 'arm64'),
            'ram': memory_mb,
            'resolution': device['resolution'].replace('x', '*'),
            'dpi': device['dpi'],
            'language': config.LANGUAGE.split('-')[0],
            'locale': config.LANGUAGE,
            'region': config.REGION,
            'sys_region': config.REGION,
            'timezone': 'America/Mexico_City',
            'tz_name': 'America/Mexico_City',
            'tz_offset': -21600,
            'carrier_region': config.REGION,
            'mcc_mnc': '334020',
            'ac': 'wifi',
            'ac2': 'wifi',
            'build_number': device['build_number'],
            'uoo': 0,
            'is_my_cn': 0,
            'ssmix': 'a',
            'device_id_str': device['device_id'],
            'sdk_version': '2',
            'x-tt-dm-status': 'login=0;ct=1;rt=1',
            'ts': timestamp_seconds,
            'watermark_version': '1'
        }
        network_payload = {
            'type': 'wifi',
            'is_cellular': False,
            'wifi_ssid': f"WIFI_{device['device_brand']}",
            'signal_strength': random.randint(-60, -30)
        }
        playback_payload = {
            'item_id': video_id,
            'play_delta': 1,
            'play_type': 0,
            'pull_type': 0,
            'play_reason': 0,
            'play_status': 0,
            'player_type': 'native',
            'video_from': 0,
            'play_delta_model': 'immediate',
            'video_duration': playback_duration_ms,
            'watch_duration': watch_time_ms,
            'buffer_time': random.randint(200, 600),
            'play_progress': random.randint(96, 100),
            'is_auto_play': True,
            'is_play_buffer': False,
            'session_id': session_id,
            'play_job_id': session_id,
            'player_session_id': session_id,
            'extra': {
                'enter_from': 'recommendation',
                'is_fullscreen': True,
                'is_muted': False,
                'speed': 1.0
            },
            'network': network_payload,
            'header': header_payload
        }
        body_string = json.dumps(playback_payload, separators=(',', ':'))
        return playback_payload, body_string

    def _build_headers(self, query_string: str, device: Dict, body: str = "") -> Dict[str, str]:
        """
        Construye los headers completos para el request
        
        Args:
            query_string: Query string de la URL
            device: Perfil del dispositivo
            body: Body del request (si POST)
        
        Returns:
            Dict de headers
        """
        import hashlib
        
        # Copiar headers base
        headers = self.base_headers.copy()
        
        # Ajustar content-type según payload y calcular x-ss-stub
        if body:
            headers['content-type'] = 'application/json; charset=UTF-8'
            x_ss_stub = hashlib.md5(body.encode()).hexdigest()
        else:
            headers['content-type'] = 'application/x-www-form-urlencoded; charset=UTF-8'
            x_ss_stub = "0" * 32  # 32 ceros si no hay body
        
        headers['x-ss-stub'] = x_ss_stub
        
        # User-Agent dinámico actualizado (versión más reciente)
        headers['user-agent'] = (
            f"com.zhiliaoapp.musically/{config.VERSION_CODE} "
            f"(Linux; U; Android {device['android_version']}; "
            f"{config.LANGUAGE}; {device['device_model']}; "
            f"Build/{device['build_number']}; "
            f"Cronet/TTNetVersion:d0e3b44e 2024-01-15 "
            f"QuicVersion:7d8f7ea5 2023-12-20)"
        )
        
        # Generar X-Gorgon y X-Khronos con el x-ss-stub correcto
        gorgon_headers = self.gorgon_generator.generate_headers(query_string, body, x_ss_stub)
        headers.update(gorgon_headers)
        
        # NUEVO: Generar X-Argus (firma de seguridad completa)
        try:
            timestamp = int(gorgon_headers['X-Khronos'])  # Usar mismo timestamp
            x_argus = self.argus_generator.generate(
                params=query_string,
                stub=x_ss_stub,
                timestamp=timestamp
            )
            headers['x-argus'] = x_argus
            log_debug(f"X-Argus generado: {x_argus[:30]}...")
        except Exception as e:
            log_warning(f"Error generando X-Argus: {e}")
        
        # NUEVO: Generar X-Ladon (header adicional de seguridad)
        try:
            x_ladon = self.ladon_generator.generate(timestamp)
            headers['x-ladon'] = x_ladon
            log_debug(f"X-Ladon generado: {x_ladon[:30]}...")
        except Exception as e:
            log_warning(f"Error generando X-Ladon: {e}")
        
        # Actualizar timestamp dinámico
        headers['x-ss-req-ticket'] = str(int(time.time() * 1000))
        
        # Accept-encoding actualizado
        headers['accept-encoding'] = 'gzip, deflate, br'
        
        # Randomizar orden de headers si está configurado
        if config.RANDOMIZE_HEADER_ORDER:
            headers = self._randomize_dict_order(headers)
        
        return headers
    
    def _randomize_dict_order(self, d: Dict) -> Dict:
        """Randomiza el orden de un diccionario (anti-fingerprint)"""
        import random
        items = list(d.items())
        random.shuffle(items)
        return dict(items)
    
    def _get_or_rotate_device(self) -> Dict:
        """Obtiene el dispositivo actual o rota si es necesario"""
        if self.current_device is None:
            self.current_device = self.device_generator.get_device()
            self.requests_with_current_device = 0
            log_debug(f"Usando dispositivo: {self.current_device['device_brand']} {self.current_device['device_model']}")
        
        self.requests_with_current_device += 1
        
        # Rotar dispositivo cada X requests
        if self.requests_with_current_device >= config.REQUESTS_PER_DEVICE_ROTATION:
            log_debug("Rotando dispositivo...")
            self.current_device = self.device_generator.get_device()
            self.requests_with_current_device = 0
        
        return self.current_device
    
    def send_view(self, video_id: str) -> Tuple[bool, str]:
        """
        Envía una view al video especificado
        
        Args:
            video_id: ID del video de TikTok
        
        Returns:
            Tuple (success: bool, message: str)
        """
        timer = Timer()
        timer.start()
        
        try:
            # Obtener dispositivo y proxy
            device = self._get_or_rotate_device()
            proxy = self.proxy_manager.get_next_proxy()
            
            # Construir URL y parámetros
            params = self._build_query_params(video_id, device)
            query_string = urlencode(params)
            url = f"{config.TIKTOK_API_BASE}{config.VIEW_ENDPOINT}?{query_string}"
            
            # Construir body + headers con payload idéntico al de la app
            body_params, body_string = self._build_body(video_id, device)
            headers = self._build_headers(query_string, device, body_string)
            
            # Configurar proxies
            proxies = self.proxy_manager.format_proxy_for_requests(proxy)
            
            # Simular comportamiento humano antes del request
            if config.SIMULATE_HUMAN_BEHAVIOR:
                human_sleep()
            
            # Enviar request
            log_debug(f"Enviando view al video {video_id}...")
            
            response = self.session.post(
                url,
                headers=headers,
                data=body_string,
                proxies=proxies,
                timeout=config.TIMEOUT,
                verify=False  # Evitar problemas con certificados de proxies
            )
            
            timer.stop()
            
            # Procesar respuesta
            return self._process_response(response, proxy, timer.elapsed_ms())
        
        except requests.exceptions.Timeout:
            self.failed_requests += 1
            self.proxy_manager.record_failure(proxy, ban=False)
            return False, "Timeout"
        
        except requests.exceptions.ProxyError:
            self.failed_requests += 1
            self.proxy_manager.record_failure(proxy, ban=True)
            return False, "Proxy error (baneado)"
        
        except requests.exceptions.ConnectionError:
            self.failed_requests += 1
            self.proxy_manager.record_failure(proxy, ban=False)
            return False, "Connection error"
        
        except Exception as e:
            self.failed_requests += 1
            log_error(f"Error inesperado: {e}")
            return False, f"Error: {str(e)}"
    
    def _process_response(
        self,
        response: requests.Response,
        proxy: Optional[str],
        latency_ms: int
    ) -> Tuple[bool, str]:
        """
        Procesa la respuesta del servidor TikTok
        
        Args:
            response: Respuesta HTTP
            proxy: Proxy utilizado
            latency_ms: Latencia en milisegundos
        
        Returns:
            Tuple (success: bool, message: str)
        """
        self.total_requests += 1
        
        status_code = response.status_code
        
        # Respuesta exitosa (200)
        if status_code == 200:
            try:
                data = response.json()
                
                # Verificar si TikTok aceptó la view
                if data.get('status_code') == 0:
                    self.successful_requests += 1
                    self.proxy_manager.record_success(proxy)
                    
                    if config.LOG_SUCCESS:
                        log_success(f"✓ View registrada | Latencia: {latency_ms}ms")
                    
                    return True, "Success"
                
                # TikTok rechazó la request
                else:
                    self.failed_requests += 1
                    error_msg = data.get('status_msg', 'Unknown error')
                    
                    if config.LOG_ERRORS:
                        log_warning(f"Request rechazada: {error_msg}")
                    
                    # Detectar posibles bans
                    if 'risk' in error_msg.lower() or 'verify' in error_msg.lower():
                        self.proxy_manager.record_failure(proxy, ban=True)
                        return False, f"Posible ban: {error_msg}"
                    
                    return False, error_msg
            
            except json.JSONDecodeError:
                self.failed_requests += 1
                log_error("Respuesta no es JSON válido")
                return False, "Invalid JSON response"
        
        # Rate limit (429)
        elif status_code == 429:
            self.failed_requests += 1
            self.proxy_manager.record_failure(proxy, ban=True)
            log_warning("⚠ Rate limit detectado - Proxy probablemente baneado")
            return False, "Rate limit"
        
        # Forbidden (403)
        elif status_code == 403:
            self.failed_requests += 1
            self.proxy_manager.record_failure(proxy, ban=True)
            log_warning("⚠ Acceso prohibido - Headers inválidos o proxy baneado")
            return False, "Forbidden"
        
        # Otros códigos de error
        else:
            self.failed_requests += 1
            self.proxy_manager.record_failure(proxy, ban=False)
            
            if config.LOG_ERRORS:
                log_error(f"HTTP {status_code}: {response.text[:100]}")
            
            return False, f"HTTP {status_code}"
    
    def send_multiple_views(self, video_id: str, count: int) -> Dict[str, int]:
        """
        Envía múltiples views secuenciales
        
        Args:
            video_id: ID del video
            count: Número de views a enviar
        
        Returns:
            Dict con estadísticas
        """
        log_info(f"Enviando {count} views al video {video_id}...")
        
        successes = 0
        failures = 0
        
        for i in range(count):
            success, message = self.send_view(video_id)
            
            if success:
                successes += 1
            else:
                failures += 1
            
            # Log de progreso cada N requests
            if (i + 1) % config.STATS_INTERVAL == 0:
                self.print_stats()
        
        return {
            'total': count,
            'successes': successes,
            'failures': failures,
            'success_rate': (successes / count * 100) if count > 0 else 0
        }
    
    def get_stats(self) -> Dict[str, int]:
        """Obtiene las estadísticas actuales"""
        return {
            'total_requests': self.total_requests,
            'successful_requests': self.successful_requests,
            'failed_requests': self.failed_requests,
            'success_rate': (
                self.successful_requests / self.total_requests * 100
                if self.total_requests > 0 else 0
            )
        }
    
    def print_stats(self) -> None:
        """Imprime estadísticas actuales"""
        from core.utils import log_stats
        
        stats = self.get_stats()
        log_stats(
            stats['successful_requests'],
            stats['failed_requests'],
            stats['success_rate']
        )
    
    def reset_stats(self) -> None:
        """Reinicia las estadísticas"""
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        log_info("Estadísticas reiniciadas")


# ============================================================================
# FUNCIONES DE CONVENIENCIA
# ============================================================================

def create_requester(
    device_generator: DeviceGenerator,
    proxy_manager: ProxyManager,
    headers_file: str
) -> TikTokRequester:
    """
    Crea un requester configurado
    
    Args:
        device_generator: Generador de dispositivos
        proxy_manager: Gestor de proxies
        headers_file: Archivo de headers base
    
    Returns:
        Instancia de TikTokRequester
    """
    # Cargar headers base
    try:
        with open(headers_file, 'r', encoding='utf-8') as f:
            base_headers = json.load(f)
        
        # Remover comentarios
        base_headers = {k: v for k, v in base_headers.items() if not k.startswith('_')}
        
    except Exception as e:
        log_error(f"Error cargando headers: {e}")
        base_headers = {}
    
    return TikTokRequester(device_generator, proxy_manager, base_headers)


# Deshabilitar warnings de SSL
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
