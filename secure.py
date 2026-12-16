import base64, hashlib, os
import numpy as np
from cryptography.fernet import Fernet, InvalidToken
from strategies import EmbeddingStrategy

class RandomLSB(EmbeddingStrategy):
    """Password se bani hui random tarteeb."""
    def __init__(self, password):
        self._seed = int.from_bytes(hashlib.sha256(password.encode()).digest()[:8], "big")
    def order(self, size): return np.random.default_rng(self._seed).permutation(size)

class Cipher:
    def __init__(self, password): self._password = password.encode()
    def _fernet(self, salt):
        key = hashlib.pbkdf2_hmac("sha256", self._password, salt, 600_000)
        return Fernet(base64.urlsafe_b64encode(key))
    def encrypt(self, data):
        salt = os.urandom(16)
        return salt + self._fernet(salt).encrypt(data)
    def decrypt(self, data):
        try:
            return self._fernet(data[:16]).decrypt(data[16:])
        except InvalidToken:
            raise ValueError("Password galat hai.")