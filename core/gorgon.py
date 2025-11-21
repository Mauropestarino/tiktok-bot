"""
X-Gorgon Generator (Algoritmo Real de TikTok)
==============================================
Basado en: https://github.com/ssovit/x-gorogn-khronos-argus-ladon
Implementación completa del algoritmo reverse-engineered
"""

import hashlib
from copy import deepcopy
import time
from typing import Dict, Optional
from core.utils import log_debug, get_timestamp_seconds


class XGorgon:
    """
    Generador del header X-Gorgon v0404 para TikTok API.
    Utiliza el algoritmo real reverse-engineered.
    """
    
    def __encryption(self):
        """Genera la tabla de transformación hex"""
        tmp = ''
        hex_zu = []
        for i in range(0, 256):
            hex_zu.append(i)
        for i in range(0, 256):
            if i == 0:
                A = 0
            elif tmp:
                A = tmp
            else:
                A = hex_zu[i - 1]
            B = self.hex_str[i % 8]
            if A == 85:
                if i != 1:
                    if tmp != 85:
                        A = 0
            C = A + i + B
            while C >= 256:
                C = C - 256
            if C < i:
                tmp = C
            else:
                tmp = ''
            D = hex_zu[C]
            hex_zu[i] = D
        return hex_zu

    def __initialize(self, input, hex_zu):
        """Inicializa el gorgon con la tabla de transformación"""
        tmp_add = []
        tmp_hex = deepcopy(hex_zu)
        for i in range(self.length):
            A = input[i]
            if not tmp_add:
                B = 0
            else:
                B = tmp_add[-1]
            C = hex_zu[i + 1] + B
            while C >= 256:
                C = C - 256
            tmp_add.append(C)
            D = tmp_hex[C]
            tmp_hex[i + 1] = D
            E = D + D
            while E >= 256:
                E = E - 256
            F = tmp_hex[E]
            G = A ^ F
            input[i] = G
        return input

    def __handle(self, input):
        """Maneja las transformaciones bit a bit"""
        for i in range(self.length):
            A = input[i]
            B = self.__reverse(A)
            C = input[(i + 1) % self.length]
            D = B ^ C
            E = self.__RBIT(D)
            F = E ^ self.length
            G = ~F
            while G < 0:
                G += 4294967296
            H = int(hex(G)[-2:], 16)
            input[i] = H
        return input

    def __main(self, gorgon):
        """Genera el string final de X-Gorgon"""
        result = ''
        for item in self.__handle(self.__initialize(gorgon, self.__encryption())):
            result = result + self.__hex2string(item)
        return '0404{hash1}{hash2}{hash3}{hash4}{hash5}'.format(
            hash1=self.__hex2string(self.hex_str[7]),
            hash2=self.__hex2string(self.hex_str[3]),
            hash3=self.__hex2string(self.hex_str[1]),
            hash4=self.__hex2string(self.hex_str[6]),
            hash5=result)

    def __init__(self):
        """Inicializa los parámetros del algoritmo"""
        self.length = 20
        # hex_str específico para TikTok v0404
        self.hex_str = [30, 64, 224, 217, 147, 69, 0, 180]

    def __reverse(self, num):
        """Reverse de 2 caracteres hex"""
        tmp_string = hex(num)[2:]
        if len(tmp_string) < 2:
            tmp_string = '0' + tmp_string
        return int(tmp_string[1:] + tmp_string[:1], 16)

    def __RBIT(self, num):
        """Reverse bit operation"""
        result = ''
        tmp_string = bin(num)[2:]
        while len(tmp_string) < 8:
            tmp_string = '0' + tmp_string
        for i in range(0, 8):
            result = result + tmp_string[7 - i]
        return int(result, 2)

    def __hex2string(self, num):
        """Convierte número a string hexadecimal de 2 caracteres"""
        tmp_string = hex(num)[2:]
        if len(tmp_string) < 2:
            tmp_string = '0' + tmp_string
        return tmp_string

    def calculate(self, params: str, headers={}):
        """
        Calcula X-Gorgon y X-Khronos para una request.
        
        Args:
            params: Query string de la URL (sin ?)
            headers: Dict con headers (debe incluir x-ss-stub si hay body)
            
        Returns:
            Dict con {'X-Gorgon': '...', 'X-Khronos': '...'}
        """
        gorgon = []
        headers2 = {}
        
        # Timestamp actual en hex
        Khronos = hex(int(time.time()))[2:]
        
        # MD5 de los parámetros (primeros 4 bytes)
        url_md5 = hashlib.md5(params.encode("UTF-8")).hexdigest()
        for i in range(0, 4):
            gorgon.append(int(url_md5[2 * i: 2 * i + 2], 16))

        # Normalizar headers a lowercase
        for k, v in headers.items():
            headers2[k.lower()] = v

        # MD5 del body si existe x-ss-stub (siguientes 4 bytes)
        if "x-ss-stub" in headers2:
            data_md5 = headers2['x-ss-stub']
            for i in range(0, 4):
                gorgon.append(int(data_md5[2 * i: 2 * i + 2], 16))
        else:
            for i in range(0, 4):
                gorgon.append(0)
                
        # MD5 de las cookies si existen (siguientes 4 bytes)
        if "cookie" in headers2:
            cookie_md5 = hashlib.md5(
                headers2['cookie'].encode("UTF-8")).hexdigest()
            for i in range(0, 4):
                gorgon.append(int(cookie_md5[2 * i: 2 * i + 2], 16))
        else:
            for i in range(0, 4):
                gorgon.append(0)

        # 4 bytes de padding
        for i in range(0, 4):
            gorgon.append(0)
            
        # Timestamp en los últimos 4 bytes
        for i in range(0, 4):
            gorgon.append(int(Khronos[2 * i: 2 * i + 2], 16))
            
        return {
            'X-Gorgon': self.__main(gorgon), 
            'X-Khronos': str(int(Khronos, 16))
        }


class GorgonGenerator:
    """
    Wrapper para mantener compatibilidad con código existente.
    Usa la implementación real de XGorgon.
    """
    
    def __init__(self):
        """Inicializa el generador usando XGorgon real"""
        self.xgorgon = XGorgon()
        self.last_khronos = 0
    
    def generate_x_gorgon(
        self,
        query_string: str,
        body: Optional[str] = None,
        timestamp: Optional[int] = None,
        stub: Optional[str] = None
    ) -> str:
        """
        Genera el header X-Gorgon usando el algoritmo real.
        
        Args:
            query_string: Query string completo de la URL
            body: Body del request (si POST)
            timestamp: Timestamp en segundos (None = usar actual)
            stub: X-SS-Stub (MD5 del body o 32 ceros)
        
        Returns:
            Valor del header X-Gorgon
        """
        # Si no se proporcionó stub, calcularlo
        if stub is None:
            if body:
                stub = hashlib.md5(body.encode()).hexdigest()
            else:
                stub = "0" * 32
        
        # Preparar headers para XGorgon
        headers = {'x-ss-stub': stub}
        
        # Calcular usando algoritmo real
        result = self.xgorgon.calculate(query_string, headers)
        
        log_debug(f"X-Gorgon generado: {result['X-Gorgon'][:20]}...")
        return result['X-Gorgon']
    
    def generate_x_khronos(self, timestamp: Optional[int] = None) -> str:
        """
        Genera el header X-Khronos usando el algoritmo real.
        
        Args:
            timestamp: Timestamp en segundos (None = usar actual)
        
        Returns:
            Valor del header X-Khronos
        """
        # XGorgon.calculate() ya retorna X-Khronos
        # Lo usamos directamente
        if timestamp is None:
            timestamp = int(time.time())
        
        return str(timestamp)
    
    def generate_headers(
        self,
        query_string: str,
        body: Optional[str] = None,
        stub: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Genera ambos headers X-Gorgon y X-Khronos usando algoritmo real.
        
        Args:
            query_string: Query string de la URL
            body: Body del request
            stub: X-SS-Stub (MD5 del body o 32 ceros)
        
        Returns:
            Dict con X-Gorgon y X-Khronos
        """
        # Si no se proporcionó stub, calcularlo
        if stub is None:
            if body:
                stub = hashlib.md5(body.encode()).hexdigest()
            else:
                stub = "0" * 32
        
        # Usar XGorgon real que retorna ambos headers
        headers_dict = {'x-ss-stub': stub}
        result = self.xgorgon.calculate(query_string, headers_dict)
        
        log_debug(f"Headers generados: X-Gorgon={result['X-Gorgon'][:20]}..., X-Khronos={result['X-Khronos']}")
        
        return result


# Eliminar clases alternativas obsoletas para evitar errores de struct
# El algoritmo real de XGorgon es suficiente


# ============================================================================
# FUNCIONES DE CONVENIENCIA
# ============================================================================

def create_gorgon_generator(use_external: bool = False) -> GorgonGenerator:
    """
    Crea un generador de Gorgon
    
    Args:
        use_external: Ignorado, siempre usa algoritmo real
    
    Returns:
        Instancia del generador
    """
    return GorgonGenerator()


def generate_gorgon_headers(query_string: str, body: str = "") -> Dict[str, str]:
    """
    Función helper para generar headers rápidamente
    
    Args:
        query_string: Query string de la URL
        body: Body del request
    
    Returns:
        Dict con X-Gorgon y X-Khronos
    """
    generator = GorgonGenerator()
    return generator.generate_headers(query_string, body)

