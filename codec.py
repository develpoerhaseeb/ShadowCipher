# Umair Ahmad: Encoder and Decoder, Level 1

import numpy as np
from models import HEADER, Message
from strategies import SequentialLSB

class Encoder:
    def __init__(self, strategy=None): self.strategy = strategy or SequentialLSB()
    def encode(self, image, message, cipher=None):
        payload = message.pack(cipher)
        pixels = image.pixels
        if len(payload) * 8 > pixels.size:
            raise ValueError("Paigham tasveer se bara hai. Bari tasveer lo.")
        bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
        return self.strategy.embed(pixels.reshape(-1), bits).reshape(pixels.shape)

class Decoder:
    def __init__(self, strategy=None): self.strategy = strategy or SequentialLSB()
    def decode(self, image, cipher=None):
        flat = image.pixels.reshape(-1)
        head = self.strategy.extract(flat, HEADER.size)
        length = HEADER.unpack(head)[2] if head[:4] == b"STEG" else 0
        length = min(length, flat.size // 8)
        return Message.unpack(self.strategy.extract(flat, HEADER.size + length), cipher)
