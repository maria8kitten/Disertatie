from crypto_utils import CryptoEngine

# Inițializare
engine = CryptoEngine()

# 1. Generăm chei
# În realitate, AES key e a sistemului, ECDSA e a votantului
aes_key = engine.generate_aes_key()
priv_key, pub_key = engine.generate_ecdsa_keys()

# 2. Simulăm un vot
vot_original = "Vot pentru Candidatul 1"
print(f"Vot original: {vot_original}")

# 3. Criptăm votul (Confidențialitate)
nonce, criptat = engine.encrypt_vote(aes_key, vot_original)
print(f"Vot criptat (hex): {criptat.hex()}")

# 4. Semnăm votul criptat (Autenticitate)
semnatura = engine.sign_data(priv_key, criptat)
print(f"Semnatura generata.")

# 5. Verificăm validitatea
este_valid = engine.verify_signature(pub_key, semnatura, criptat)
print(f"Este semnătura validă? {este_valid}")

if este_valid:
    print("Succes! Mecanismul criptografic hibrid funcționează.")
