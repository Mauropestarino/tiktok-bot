"""
Protocol Buffers Simple Implementation
=======================================
Implementación básica de ProtoBuf para X-Argus
"""
from enum import IntEnum, unique


@unique
class ProtoFieldType(IntEnum):
    """Tipos de campos de ProtoBuf"""
    VARINT = 0
    INT64 = 1
    STRING = 2
    GROUPSTART = 3
    GROUPEND = 4
    INT32 = 5


class ProtoField:
    """Representa un campo de ProtoBuf"""
    
    def __init__(self, idx, type, val):
        self.idx = idx
        self.type = type
        self.val = val


class ProtoWriter:
    """Escribe datos en formato ProtoBuf"""
    
    def __init__(self):
        self.data = bytearray()

    def write0(self, byte):
        """Escribe un byte"""
        self.data.append(byte & 0xFF)

    def write(self, bytes):
        """Escribe múltiples bytes"""
        self.data.extend(bytes)

    def writeInt32(self, int32):
        """Escribe un int32"""
        bs = int32.to_bytes(4, byteorder='little', signed=False)
        self.write(bs)

    def writeInt64(self, int64):
        """Escribe un int64"""
        bs = int64.to_bytes(8, byteorder='little', signed=False)
        self.write(bs)

    def writeVarint(self, vint):
        """Escribe un varint"""
        vint = vint & 0xFFFFFFFF
        while (vint > 0x80):
            self.write0((vint & 0x7F) | 0x80)
            vint >>= 7
        self.write0(vint & 0x7F)

    def writeString(self, bytes):
        """Escribe un string/bytes con longitud"""
        self.writeVarint(len(bytes))
        self.write(bytes)

    def toBytes(self):
        """Retorna los bytes escritos"""
        return bytes(self.data)


class ProtoBuf:
    """
    Implementación simplificada de ProtoBuf para X-Argus
    """
    
    def __init__(self, data=None):
        self.fields = []
        if data and isinstance(data, dict):
            self.__parseDict(data)

    def __parseDict(self, data):
        """Parsea un diccionario a campos de ProtoBuf"""
        for k, v in data.items():
            if isinstance(v, int):
                self.putVarint(k, v)
            elif isinstance(v, str):
                self.putUtf8(k, v)
            elif isinstance(v, bytes):
                self.putBytes(k, v)
            elif isinstance(v, dict):
                self.putProtoBuf(k, ProtoBuf(v))

    def put(self, field: ProtoField):
        """Agrega un campo"""
        self.fields.append(field)

    def putInt32(self, idx, int32):
        """Agrega un int32"""
        self.put(ProtoField(idx, ProtoFieldType.INT32, int32))

    def putInt64(self, idx, int64):
        """Agrega un int64"""
        self.put(ProtoField(idx, ProtoFieldType.INT64, int64))

    def putVarint(self, idx, vint):
        """Agrega un varint"""
        self.put(ProtoField(idx, ProtoFieldType.VARINT, vint))

    def putBytes(self, idx, data):
        """Agrega bytes"""
        self.put(ProtoField(idx, ProtoFieldType.STRING, data))

    def putUtf8(self, idx, data):
        """Agrega string UTF-8"""
        self.put(ProtoField(idx, ProtoFieldType.STRING, data.encode('utf-8')))

    def putProtoBuf(self, idx, data):
        """Agrega otro ProtoBuf anidado"""
        self.put(ProtoField(idx, ProtoFieldType.STRING, data.toBuf()))

    def toBuf(self):
        """Convierte a bytes de ProtoBuf"""
        writer = ProtoWriter()
        for field in self.fields:
            key = (field.idx << 3) | (field.type & 7)
            writer.writeVarint(key)
            if field.type == ProtoFieldType.INT32:
                writer.writeInt32(field.val)
            elif field.type == ProtoFieldType.INT64:
                writer.writeInt64(field.val)
            elif field.type == ProtoFieldType.VARINT:
                writer.writeVarint(field.val)
            elif field.type == ProtoFieldType.STRING:
                writer.writeString(field.val)
        return writer.toBytes()
