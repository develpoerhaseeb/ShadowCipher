"""Message aur ImageFile classes."""
import struct, zlib
import numpy as np
from PIL import Image

HEADER = struct.Struct(">4sBII")  # magic, type, length, crc32
ENCRYPTED = 0x80

class Message:
    kind = None
    def to_bytes(self): raise NotImplementedError

    def pack(self, cipher=None):
        data, kind = self.to_bytes(), self.kind
        if cipher:
            data, kind = cipher.encrypt(data), kind | ENCRYPTED
        return HEADER.pack(b"STEG", kind, len(data), zlib.crc32(data)) + data

    @staticmethod
    def unpack(raw, cipher=None):
        if len(raw) < HEADER.size or raw[:4] != b"STEG":
            raise ValueError("Paigham nahi mila (ya password galat hai).")
        _, kind, length, crc = HEADER.unpack(raw[:HEADER.size])
        data = raw[HEADER.size:HEADER.size + length]
        if len(data) != length or zlib.crc32(data) != crc:
            raise ValueError("Paigham kharab ho chuka hai (checksum match nahi).")
        if kind & ENCRYPTED:
            if not cipher:
                raise ValueError("Ye paigham locked hai, password do.")
            data = cipher.decrypt(data)
        cls = {0: TextMessage, 1: FileMessage}[kind & 0x7F]
        return cls.from_bytes(data)

class TextMessage(Message):
    kind = 0
    def __init__(self, text): self.text = text
    def to_bytes(self): return self.text.encode("utf-8")
    @classmethod
    def from_bytes(cls, data): return cls(data.decode("utf-8"))

class FileMessage(Message):
    kind = 1
    def __init__(self, name, content): self.name, self.content = name, content
    def to_bytes(self):
        name = self.name.encode("utf-8")
        return struct.pack(">H", len(name)) + name + self.content
    @classmethod
    def from_bytes(cls, data):
        n = struct.unpack(">H", data[:2])[0]
        return cls(data[2:2 + n].decode("utf-8"), data[2 + n:])

class ImageFile:
    def __init__(self, source):
        self._pixels = np.array(Image.open(source).convert("RGB"))
    @property
    def pixels(self): return self._pixels.copy()
    def capacity_bytes(self): return max(self._pixels.size // 8 - HEADER.size, 0)
    @staticmethod
    def save(pixels, target): Image.fromarray(pixels).save(target, format="PNG")
