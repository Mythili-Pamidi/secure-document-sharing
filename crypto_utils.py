import json
import base64
import os
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"SDSP1"
SALT_LEN = 16
NONCE_LEN = 12

def _derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 256-bit key from the user's password."""
    kdf = Scrypt(salt=salt, length=32, n=2**14, r=8, p=1)
    return kdf.derive(password.encode("utf-8"))

def encrypt_document(document_bytes: bytes, filename: str, password: str) -> bytes:
    """Package filename + file bytes, then encrypt the package with AES-256-GCM."""
    if not document_bytes:
        raise ValueError("The selected document is empty.")
    safe_name = Path(filename).name
    payload = json.dumps({
        "filename": safe_name,
        "file_b64": base64.b64encode(document_bytes).decode("ascii")
    }).encode("utf-8")

    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = _derive_key(password, salt)
    ciphertext = AESGCM(key).encrypt(nonce, payload, MAGIC)
    return MAGIC + salt + nonce + ciphertext

def decrypt_document(package: bytes, password: str):
    """Authenticate and decrypt the package. Wrong passwords/tampering fail."""
    minimum = len(MAGIC) + SALT_LEN + NONCE_LEN + 16
    if len(package) < minimum or not package.startswith(MAGIC):
        raise ValueError("This image does not contain a supported project payload.")

    offset = len(MAGIC)
    salt = package[offset:offset + SALT_LEN]
    offset += SALT_LEN
    nonce = package[offset:offset + NONCE_LEN]
    offset += NONCE_LEN
    ciphertext = package[offset:]

    try:
        key = _derive_key(password, salt)
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, MAGIC)
        data = json.loads(plaintext.decode("utf-8"))
        filename = Path(data["filename"]).name
        file_bytes = base64.b64decode(data["file_b64"], validate=True)
        return file_bytes, filename
    except Exception as exc:
        raise ValueError("Wrong password or the encrypted data was modified/corrupted.") from exc
