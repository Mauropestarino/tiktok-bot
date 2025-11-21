"""
X-Argus Generator (TikTok Security Header)
===========================================
Basado en: https://github.com/ssovit/x-gorogn-khronos-argus-ladon
Implementación completa del header X-Argus
"""

from base64 import b64encode
from hashlib import md5
import hashlib
from random import randint, random, choice
from struct import unpack
from time import time
from urllib.parse import parse_qs

from Crypto.Cipher.AES import MODE_CBC, block_size, new
from Crypto.Util.Padding import pad

from core.protobuf import ProtoBuf
from core.simon import simon_enc
from core.sm3 import SM3


class Argus:
    """
    Generador del header X-Argus para TikTok API.
    
    X-Argus es una firma de seguridad que verifica:
    - Parámetros de la request
    - Body hash (stub)
    - Timestamp
    - Device fingerprint
    - App metadata
    """
    
    @staticmethod
    def encrypt_enc_pb(data, l):
        """
        Encripta el protobuf con XOR reverso
        
        Args:
            data: Datos a encriptar (bytes)
            l: Longitud de los datos
            
        Returns:
            Bytes encriptados
        """
        data = list(data)
        xor_array = data[:8]

        for i in range(8, l):
            data[i] ^= xor_array[i % 8]

        return bytes(data[::-1])

    @staticmethod
    def calculate_constant(code):
        """
        Calcula constante basada en versión del OS
        
        Args:
            code: Versión del OS (ej: "11.0")
            
        Returns:
            Valor constante calculado
        """
        parts = [int(digit) for digit in code.replace(".", "").zfill(6)]
        return sum(
            part * weight
            for part, weight in zip(
                parts,
                [20480, 2048, 20971520, 2097152, 1342177280, 134217728]
            )
        )

    @staticmethod
    def get_bodyhash(stub: str | None = None) -> bytes:
        """
        Genera hash SM3 del body
        
        Args:
            stub: X-SS-Stub (MD5 del body en hex)
            
        Returns:
            Primeros 6 bytes del hash SM3
        """
        return (
            SM3().sm3_hash(bytes(16))[0:6]
            if stub == None or len(stub) == 0
            else SM3().sm3_hash(bytes.fromhex(stub))[0:6]
        )

    @staticmethod
    def get_queryhash(query: str) -> bytes:
        """
        Genera hash SM3 de los parámetros
        
        Args:
            query: Query string de la URL
            
        Returns:
            Primeros 6 bytes del hash SM3
        """
        if not isinstance(query, str):
            raise ValueError("query must be a string")
        return (
            SM3().sm3_hash(bytes(16))[0:6]
            if query == None or len(query) == 0
            else SM3().sm3_hash(query.encode())[0:6]
        )

    @staticmethod
    def encrypt(xargus_bean: dict):
        """
        Encripta el bean de X-Argus usando Simon cipher + AES
        
        Args:
            xargus_bean: Diccionario con datos de X-Argus
            
        Returns:
            X-Argus encriptado en base64
        """
        # Serializar a ProtoBuf y aplicar padding PKCS#7
        protobuf = pad(bytes.fromhex(ProtoBuf(xargus_bean).toBuf().hex()), block_size)
        new_len = len(protobuf)
        
        # Claves para Simon cipher y AES
        sign_key = b"\xac\x1a\xda\xae\x95\xa7\xaf\x94\xa5\x11J\xb3\xb3\xa9}\xd8\x00P\xaa\n91L@R\x8c\xae\xc9RV\xc2\x8c"
        sm3_output = b"\xfcx\xe0\xa9ez\x0ct\x8c\xe5\x15Y\x90<\xcf\x03Q\x0eQ\xd3\xcf\xf22\xd7\x13C\xe8\x8a2\x1cS\x04"
        
        key = sm3_output[:32]
        key_list = []
        enc_pb = bytearray(new_len)

        # Preparar claves para Simon cipher
        for _ in range(2):
            key_list = key_list + list(unpack("<QQ", key[_ * 16 : _ * 16 + 16]))

        # Encriptar con Simon cipher (bloques de 16 bytes)
        for _ in range(int(new_len / 16)):
            pt = list(unpack("<QQ", protobuf[_ * 16 : _ * 16 + 16]))
            ct = simon_enc(pt, key_list)
            enc_pb[_ * 16 : _ * 16 + 8] = ct[0].to_bytes(8, byteorder="little")
            enc_pb[_ * 16 + 8 : _ * 16 + 16] = ct[1].to_bytes(8, byteorder="little")

        # XOR reverso + prefijo/sufijo
        b_buffer = Argus.encrypt_enc_pb(
            (b"\xf2\xf7\xfc\xff\xf2\xf7\xfc\xff" + enc_pb), new_len + 8
        )
        b_buffer = b"\xa6n\xad\x9fw\x01\xd0\x0c\x18" + b_buffer + b"ao"
        
        # Encriptar con AES-CBC
        cipher = new(md5(sign_key[:16]).digest(), MODE_CBC, md5(sign_key[16:]).digest())

        return b64encode(
            b"\xf2\x81" + cipher.encrypt(pad(b_buffer, block_size))
        ).decode("utf-8")

    @staticmethod
    def get_sign(
        params: None | str = None,
        stub: None | str = None,
        timestamp: int = int(time()),
        aid: int = 1233,
        license_id: int = 1611921764,
        platform: int = 0,
        channel="googleplay",
        sec_device_id: str = None,
        sdk_version: str = "v04.04.05-ov-android",
        sdk_version_int: int = 134744640,
        lanusk=None,
        lanusk_version=None,
        seed_token=None,
        seed_version=None,
    ):
        """
        Genera la firma X-Argus completa
        
        Args:
            params: Query string de la URL
            stub: X-SS-Stub (MD5 del body)
            timestamp: Timestamp unix (segundos)
            aid: Application ID (1233 para TikTok)
            license_id: License ID del SDK
            platform: 0=Android, 1=iOS
            channel: Canal de distribución
            sec_device_id: Device ID secundario
            sdk_version: Versión del SDK de Argus
            sdk_version_int: Versión del SDK como int
            lanusk: Token Lanusk (anti-bot)
            lanusk_version: Versión del token Lanusk
            seed_token: Token seed
            seed_version: Versión del token seed
            
        Returns:
            String de X-Argus en base64
        """
        params_dict = parse_qs(params) if params else {}
        
        # Construir el bean de X-Argus con todos los campos
        argus_bean = {
            1: 0x20200929 << 1,  # Magic number
            2: 2,  # Version
            3: randint(0, 0x7FFFFFFF),  # Random seed
            4: str(aid),  # App ID
            5: params_dict.get("device_id", [None])[0],  # Device ID
            6: str(license_id),  # License ID
            7: params_dict.get("version_name", [None])[0],  # App version
            8: sdk_version,  # SDK version string
            9: sdk_version_int,  # SDK version int
            10: bytes(8),  # Envcode (jailbreak detection)
            11: platform,  # Platform (0=Android, 1=iOS)
            12: timestamp << 1,  # Create time (shifted)
            13: Argus.get_bodyhash(stub),  # Body hash (SM3)
            14: Argus.get_queryhash(params),  # Query hash (SM3)
        }
        
        # Device ID secundario (opcional)
        if sec_device_id:
            argus_bean[16] = sec_device_id
        
        # Lanusk token (anti-bot avanzado)
        if lanusk and lanusk_version:
            argus_bean[18] = bytes.fromhex(
                hashlib.md5(lanusk.encode("utf-8")).hexdigest()
            )
            argus_bean[19] = SM3().sm3_hash(
                bytes.fromhex(
                    params.encode("utf-8").hex()
                    + stub
                    + lanusk_version.encode("utf-8").hex()
                )
            )
            argus_bean[20] = lanusk_version
        else:
            argus_bean[20] = "none"
        
        # Información del dispositivo
        argus_bean[20] = 738  # Unknown constant
        argus_bean[23] = {
            1: str(params_dict.get("device_type", [""])[0]),
            2: params_dict.get("os_version", [""])[0],
            3: channel,
            4: Argus.calculate_constant(params_dict.get("os_version", [""])[0]),
        }
        
        # Seed token (opcional)
        if seed_token and seed_version:
            argus_bean[24] = str(seed_token)
            argus_bean[25] = choice([2, 6, 8, 10])
            argus_bean[26] = {1: int(seed_version) << 1, 2: seed_version}
        
        # Encriptar y retornar
        return Argus.encrypt(argus_bean)


class ArgusGenerator:
    """
    Wrapper simplificado para generar X-Argus fácilmente
    """
    
    def __init__(self):
        """Inicializa el generador"""
        self.argus = Argus()
    
    def generate(
        self,
        params: str,
        stub: str = None,
        timestamp: int = None,
        device_id: str = None
    ) -> str:
        """
        Genera X-Argus para una request
        
        Args:
            params: Query string completo
            stub: X-SS-Stub (MD5 del body)
            timestamp: Timestamp (None = usar actual)
            device_id: Device ID secundario
            
        Returns:
            X-Argus en base64
        """
        if timestamp is None:
            timestamp = int(time())
        
        return Argus.get_sign(
            params=params,
            stub=stub,
            timestamp=timestamp,
            sec_device_id=device_id,
            aid=1233,
            license_id=1611921764,
            platform=0,
            channel="googleplay",
            sdk_version="v04.04.05-ov-android",
            sdk_version_int=134744640,
        )
