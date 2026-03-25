import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization

# --- Secțiunea AES (Confidențialitate) ---
def encrypt_aes(data, key):
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, data.encode(), None)
    return nonce + ciphertext

def decrypt_aes(ciphertext_with_nonce, key):
    aesgcm = AESGCM(key)
    nonce = ciphertext_with_nonce[:12]
    ciphertext = ciphertext_with_nonce[12:]
    return aesgcm.decrypt(nonce, ciphertext, None).decode()

# --- Secțiunea ECDSA (Autenticitate - ca la Daniel) ---
def generate_voter_keys():
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    return private_key, public_key

def sign_data(private_key, data):
    return private_key.sign(data.encode(), ec.ECDSA(hashes.SHA256()))

def verify_signature(public_pem, signature, data):
    public_key = serialization.load_pem_public_key(public_pem)
    try:
        public_key.verify(signature, data.encode(), ec.ECDSA(hashes.SHA256()))
        return True
    except:
        return False
