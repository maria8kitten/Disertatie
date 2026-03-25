import hashlib
import json
from datetime import datetime

class Block:
    def __init__(self, index, previous_hash, timestamp, encrypted_data, signature, public_key):
        """
        Constructorul blocului - include elementele de criptografie hibridă:
        :param index: Poziția în lanț
        :param previous_hash: Amprenta blocului precedent (Legătura de integritate)
        :param timestamp: Momentul votului
        :param encrypted_data: Votul criptat cu AES-GCM (Confidențialitate)
        :param signature: Semnătura digitală ECDSA (Autenticitate)
        :param public_key: Cheia publică a votantului (Identitate Digitală)
        """
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.encrypted_data = encrypted_data
        self.signature = signature
        self.public_key = public_key

    def compute_hash(self):
        """
        Calculează hash-ul SHA-256 al blocului curent.
        Orice modificare în date, semnătură sau hash-ul anterior va schimba acest rezultat.
        """
        # Creăm un șir de caractere care conține toate datele importante ale blocului
        # Folosim .hex() pentru datele binare (criptate/semnături) pentru a putea fi procesate corect
        block_string = (
            str(self.index) +
            str(self.previous_hash) +
            str(self.timestamp) +
            self.encrypted_data.hex() +
            self.signature.hex() +
            self.public_key.hex()
        )
        
        return hashlib.sha256(block_string.encode()).hexdigest()

def create_genesis_block():
    """
    Creează primul bloc din lanț (Blocul zero).
    Este singurul bloc care nu are un hash anterior real.
    """
    return Block(
        index=0,
        previous_hash="0",
        timestamp=str(datetime.now()),
        encrypted_data=b"Genesis Block - Sistem Initializat",
        signature=b"None",
        public_key=b"None"
    )
