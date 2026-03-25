from crypto_utils import CryptoEngine
from blockchain_engine import Blockchain

# 1. Inițializăm sistemul
crypto = CryptoEngine()
voting_blockchain = Blockchain()

# 2. Generăm cheile sistemului și ale unui alegător (Maria)
aes_key = crypto.generate_aes_key()
maria_priv_key, maria_pub_key = crypto.generate_ecdsa_keys()

print(f"--- Începe procesul de vot ---")

# 3. Maria votează
opțiune_vot = "DA pentru Propunerea 1"
print(f"Vot original: {opțiune_vot}")

# 4. Securizăm votul
nonce, criptat = crypto.encrypt_vote(aes_key, opțiune_vot)
semnatura = crypto.sign_data(maria_priv_key, criptat)

# 5. Adăugăm în Blockchain
# Transformăm totul în hex pentru a fi salvat ușor în JSON/DB
new_block = voting_blockchain.add_block(
    encrypted_data=criptat.hex(),
    signature=semnatura.hex(),
    nonce=nonce.hex()
)

print(f"Bloc adăugat cu succes la indexul {new_block.index}!")
print(f"Hash bloc curent: {new_block.hash}")
print(f"Hash anterior: {new_block.previous_hash}")

# 6. Verificăm integritatea lanțului
print(f"--- Verificare Integritate ---")
is_valid = voting_blockchain.is_chain_valid()
print(f"Este blockchain-ul valid și intact? {is_valid}")
