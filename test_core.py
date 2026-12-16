"""Core tests: python test_core.py"""
import io
import numpy as np
from codec import Encoder, Decoder
from models import ImageFile, Message, TextMessage, FileMessage
from secure import RandomLSB, Cipher
from keys import LockCipher, KeyCipher, new_keys

def image():
    buf = io.BytesIO()
    ImageFile.save(np.random.default_rng(1).integers(0, 256, (100, 100, 3), dtype=np.uint8), buf)
    return ImageFile(buf)

def stego(msg, strategy=None, cipher=None):
    buf = io.BytesIO()
    ImageFile.save(Encoder(strategy).encode(image(), msg, cipher), buf)
    return ImageFile(buf)

def raises(fn):
    try: fn()
    except ValueError: return True
    return False

# text aur file round-trip
assert Decoder().decode(stego(TextMessage("salam"))).text == "salam"
assert Decoder().decode(stego(FileMessage("a.txt", b"123"))).content == b"123"
# capacity
assert image().capacity_bytes() == 100 * 100 * 3 // 8 - 13
# kharab data: CRC pakra jana chahiye
raw = bytearray(TextMessage("hello").pack()); raw[-1] ^= 1
assert raises(lambda: Message.unpack(bytes(raw)))
# password: sahi chale, ghalat na chale
pw = stego(TextMessage("raaz"), RandomLSB("pw"), Cipher("pw"))
assert Decoder(RandomLSB("pw")).decode(pw, Cipher("pw")).text == "raaz"
assert raises(lambda: Decoder(RandomLSB("bad")).decode(pw, Cipher("bad")))
# taala aur chaabi
public, private = new_keys()
locked = stego(TextMessage("sirf tumhare liye"), cipher=LockCipher(public))
assert Decoder().decode(locked, KeyCipher(private)).text == "sirf tumhare liye"
assert raises(lambda: Decoder().decode(locked, KeyCipher(new_keys()[1])))
# bara paigham: capacity error
assert raises(lambda: Encoder().encode(image(), FileMessage("big", bytes(5000))))
print("Sab tests pass")