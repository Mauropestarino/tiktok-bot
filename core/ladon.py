"""
X-Ladon Generator (TikTok Security Header)
===========================================
Basado en: https://github.com/ssovit/x-gorogn-khronos-argus-ladon
Header adicional de seguridad
"""

import base64
import ctypes
import hashlib
from os import urandom


def md5bytes(data: bytes) -> str:
    """Calcula MD5 de bytes y retorna hex"""
    m = hashlib.md5()
    m.update(data)
    return m.hexdigest()


def validate(num):
    """Valida que el número esté en rango uint64"""
    return num & 0xFFFFFFFFFFFFFFFF


def __ROR__(value: ctypes.c_ulonglong, count: int) -> ctypes.c_ulonglong:
    """Rotate right operation"""
    nbits = ctypes.sizeof(value) * 8
    count %= nbits
    low = ctypes.c_ulonglong(value.value << (nbits - count)).value
    value = ctypes.c_ulonglong(value.value >> count).value
    value = value | low
    return value


def encrypt_ladon_input(hash_table, input_data):
    """
    Encripta un bloque de 16 bytes con el algoritmo de Ladon
    
    Args:
        hash_table: Tabla de hash generada
        input_data: Datos de entrada (16 bytes)
        
    Returns:
        Datos encriptados (26 bytes)
    """
    data0 = int.from_bytes(input_data[:8], byteorder="little")
    data1 = int.from_bytes(input_data[8:], byteorder="little")

    for i in range(0x22):  # 34 rondas
        hash_val = int.from_bytes(hash_table[i * 8 : (i + 1) * 8], byteorder="little")
        data1 = validate(hash_val ^ (data0 + ((data1 >> 8) | (data1 << (64 - 8)))))
        data0 = validate(data1 ^ ((data0 >> 0x3D) | (data0 << (64 - 0x3D))))

    output_data = bytearray(26)
    output_data[:8] = data0.to_bytes(8, byteorder="little")
    output_data[8:] = data1.to_bytes(8, byteorder="little")

    return bytes(output_data)


def padding_size(size: int) -> int:
    """Calcula el tamaño con padding PKCS#7"""
    mod = size % 16
    if mod > 0:
        return size + (16 - mod)
    return size


def pkcs7_padding_pad_buffer(buffer: bytearray, data_length: int, buffer_size: int, modulus: int) -> int:
    """Aplica padding PKCS#7 al buffer"""
    pad_byte = modulus - (data_length % modulus)
    if data_length + pad_byte > buffer_size:
        return -pad_byte
    for i in range(pad_byte):
        buffer[data_length + i] = pad_byte
    return pad_byte


def encrypt_ladon(md5hex: bytes, data: bytes, size: int):
    """
    Encripta datos con el algoritmo Ladon completo
    
    Args:
        md5hex: MD5 de la clave en hex (bytes)
        data: Datos a encriptar
        size: Tamaño de los datos
        
    Returns:
        Datos encriptados
    """
    hash_table = bytearray(272 + 16)
    hash_table[:32] = md5hex

    temp = []
    for i in range(4):
        temp.append(int.from_bytes(hash_table[i * 8 : (i + 1) * 8], byteorder="little"))

    buffer_b0 = temp[0]
    buffer_b8 = temp[1]
    temp.pop(0)
    temp.pop(0)

    # Generar tabla de hash (34 entradas)
    for i in range(0, 0x22):
        x9 = buffer_b0
        x8 = buffer_b8
        x8 = validate(__ROR__(ctypes.c_ulonglong(x8), 8))
        x8 = validate(x8 + x9)
        x8 = validate(x8 ^ i)
        temp.append(x8)
        x8 = validate(x8 ^ __ROR__(ctypes.c_ulonglong(x9), 61))
        
        # Escribir en hash_table
        hash_table[i * 8 + 8 : i * 8 + 16] = x8.to_bytes(8, byteorder="little")
        
        buffer_b0 = x8
        buffer_b8 = temp[0]
        temp.pop(0)

    new_size = padding_size(size)

    # Aplicar padding
    input_buf = bytearray(new_size)
    input_buf[:size] = data
    pkcs7_padding_pad_buffer(input_buf, size, new_size, 16)

    output = bytearray(new_size)

    # Encriptar por bloques de 16 bytes
    for i in range(new_size // 16):
        output[i * 16 : (i + 1) * 16] = encrypt_ladon_input(
            hash_table, input_buf[i * 16 : (i + 1) * 16]
        )

    return output


def ladon_encrypt(
    timestamp: int,
    license_id: int = 1611921764,
    aid: int = 1233,
    random_bytes: bytes = urandom(4)
) -> str:
    """
    Encripta el payload de X-Ladon
    
    Args:
        timestamp: Timestamp unix (debe coincidir con X-Khronos)
        license_id: License ID del SDK
        aid: Application ID (1233 para TikTok)
        random_bytes: 4 bytes aleatorios para el salt
        
    Returns:
        X-Ladon en base64
    """
    # Construir datos: "timestamp-license_id-aid"
    data = f"{timestamp}-{license_id}-{aid}"

    # Generar clave MD5
    keygen = random_bytes + str(aid).encode()
    md5hex = md5bytes(keygen)

    size = len(data)
    new_size = padding_size(size)

    # Encriptar
    output = bytearray(new_size + 4)
    output[:4] = random_bytes
    output[4:] = encrypt_ladon(md5hex.encode(), data.encode(), size)

    return base64.b64encode(bytes(output)).decode()


class Ladon:
    """Generador de X-Ladon"""
    
    @staticmethod
    def encrypt(timestamp: int, license_id: int = 1611921764, aid: int = 1233) -> str:
        """
        Genera X-Ladon
        
        Args:
            timestamp: Timestamp unix (debe coincidir con X-Khronos)
            license_id: License ID
            aid: Application ID
            
        Returns:
            X-Ladon en base64
        """
        return ladon_encrypt(timestamp, license_id, aid)


class LadonGenerator:
    """Wrapper simplificado"""
    
    def __init__(self):
        """Inicializa el generador"""
        self.ladon = Ladon()
    
    def generate(self, timestamp: int) -> str:
        """
        Genera X-Ladon para una request
        
        Args:
            timestamp: Timestamp unix (usar el mismo de X-Khronos)
            
        Returns:
            X-Ladon en base64
        """
        return Ladon.encrypt(timestamp)
