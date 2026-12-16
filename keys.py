"""Taala aur chaabi (public key encryption)."""
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import rsa, padding

OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)

def new_keys():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private = key.private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption())
    public = key.public_key().public_bytes(ser.Encoding.PEM, ser.PublicFormat.SubjectPublicKeyInfo)
    return public, private

class LockCipher:
    """Sirf band kar sakta hai."""
    def __init__(self, public_pem): self._key = ser.load_pem_public_key(public_pem)
    def encrypt(self, data):
        secret = Fernet.generate_key()
        return self._key.encrypt(secret, OAEP) + Fernet(secret).encrypt(data)

class KeyCipher:
    """Sirf asli chaabi wala khol sakta hai."""
    def __init__(self, private_pem): self._key = ser.load_pem_private_key(private_pem, password=None)
    def decrypt(self, data):
        try:
            secret = self._key.decrypt(data[:256], OAEP)
            return Fernet(secret).decrypt(data[256:])
        except (ValueError, InvalidToken):
            raise ValueError("Ye chaabi is paigham ki nahi hai.")