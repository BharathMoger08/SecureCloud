# apps/users/services.py
import base64
import os
import binascii
import pyotp
from datetime import timedelta
from django.conf import settings
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.contrib.auth.hashers import make_password, check_password
import qrcode
import io
import uuid
from .models import MFAToken
from django.utils import timezone


# ----- Encryption helpers (AES-GCM with 256-bit key) -----
def encrypt_secret(plaintext: str):
    """
    Encrypt plaintext (string) with SERVER_MASTER_KEY using AESGCM.
    Returns dict with base64-encoded ciphertext and nonce.
    """
    key = settings.SERVER_MASTER_KEY  # bytes (32)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return {
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "nonce": base64.b64encode(nonce).decode(),
    }


def decrypt_secret(ciphertext_b64: str, nonce_b64: str):
    """
    Decrypt AES-GCM encrypted data that was base64-encoded.
    """
    key = settings.SERVER_MASTER_KEY
    aesgcm = AESGCM(key)
    ciphertext = base64.b64decode(ciphertext_b64)
    nonce = base64.b64decode(nonce_b64)
    plaintext_bytes = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext_bytes.decode()


# ----- TOTP helpers -----
def generate_totp_secret():
    return pyotp.random_base32()


def provisioning_uri(secret: str, account_name: str, issuer_name: str):
    totp = pyotp.TOTP(secret)
    return totp.provisioning_uri(name=account_name, issuer_name=issuer_name)


def get_qr_data_url(provisioning_uri_value: str):
    img = qrcode.make(provisioning_uri_value)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/png;base64,{b64}"


def verify_totp_code(secret: str, code: str, window: int = 1) -> bool:
    totp = pyotp.TOTP(secret)
    try:
        return totp.verify(code, valid_window=window)
    except Exception:
        return False


# ----- Recovery codes -----
def generate_recovery_codes(n=8):
    codes = []
    hashed = []
    for _ in range(n):
        raw = "-".join([
            binascii.hexlify(os.urandom(2)).decode()[:4].upper(),
            binascii.hexlify(os.urandom(2)).decode()[:4].upper(),
        ])
        codes.append(raw)
        hashed.append(make_password(raw))
    return codes, hashed


def verify_and_mark_recovery_code(user, plain_code):
    from .models import RecoveryCode
    for rec in RecoveryCode.objects.filter(user=user, used=False):
        if check_password(plain_code, rec.code_hash):
            rec.used = True
            rec.save()
            return True
    return False


# ----- MFAToken helper -----
def create_mfa_token(user, minutes_valid=5):
    token = uuid.uuid4()
    expires_at = timezone.now() + timedelta(minutes=minutes_valid)
    mfa_challenge = MFAToken.objects.create(
        user=user,
        token=token,
        expires_at=expires_at
    )
    return mfa_challenge
