# apps/core/utils_file_crypto.py
import os
import base64
import hashlib
from django.conf import settings
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# NOTE: settings.SERVER_MASTER_KEY is already base64-decoded bytes in your settings.py
# If it's not, ensure SERVER_MASTER_KEY is bytes of length 32.

def sha256_checksum_bytes(data: bytes) -> str:
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()

def sha256_file_path(path: str, chunk_size: int = 8192) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def encrypt_bytes(plaintext_bytes: bytes) -> dict:
    """
    Encrypt plaintext bytes with AESGCM using SERVER_MASTER_KEY.
    Returns dict with base64 ciphertext and base64 nonce.
    ciphertext returned contains tag appended (AESGCM format).
    """
    key = settings.SERVER_MASTER_KEY
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext_bytes, None)
    return {
        "ciphertext_b64": base64.b64encode(ciphertext).decode(),
        "nonce_b64": base64.b64encode(nonce).decode()
    }

def decrypt_bytes_from_b64(ciphertext_b64: str, nonce_b64: str) -> bytes:
    key = settings.SERVER_MASTER_KEY
    aesgcm = AESGCM(key)
    ciphertext = base64.b64decode(ciphertext_b64)
    nonce = base64.b64decode(nonce_b64)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext

def encrypt_file_on_disk(src_path: str, dest_path: str) -> dict:
    """
    Read file at src_path, encrypt, and write encrypted bytes to dest_path.
    Returns metadata dict: size, checksum, ciphertext_b64, nonce_b64
    But for files we will store the encrypted file on disk and separate nonce/checksum in DB.
    """
    with open(src_path, "rb") as f:
        data = f.read()
    checksum = sha256_checksum_bytes(data)
    enc = encrypt_bytes(data)
    # write binary ciphertext to dest_path
    ciphertext = base64.b64decode(enc["ciphertext_b64"])
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, "wb") as out:
        out.write(ciphertext)
    return {"original_checksum": checksum, "nonce_b64": enc["nonce_b64"], "encrypted_size": os.path.getsize(dest_path)}

def decrypt_file_to_bytes(encrypted_path: str, nonce_b64: str) -> bytes:
    """
    Read encrypted file from disk, decrypt, and return plaintext bytes.
    """
    with open(encrypted_path, "rb") as f:
        ciphertext = f.read()
    ciphertext_b64 = base64.b64encode(ciphertext).decode()
    plaintext = decrypt_bytes_from_b64(ciphertext_b64, nonce_b64)
    return plaintext
