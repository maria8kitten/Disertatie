from flask import Flask
from blockchain_engine import db, Blockchain
from crypto_utils import CryptoEngine

# 1. Configurare aplicație pentru test
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///voting.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    crypto = CryptoEngine()
    bc = Blockchain()
    
    # 2. Generăm datele pentru un vot nou
    aes_key = crypto.generate_aes_key()
    priv_key, pub_key = crypto.generate_ecdsa_keys()
    
    opțiune = "Vot pentru Candidatul X"
    nonce, criptat = crypto.encrypt_vote(aes_key, opțiune)
    semnatura = crypto.sign_data(priv_key, criptat)
    
    # 3. Salvăm în Blockchain (Baza de date)
    print("Se inserează votul în baza de date...")
    new_block = bc.add_block(
        encrypted_data=criptat.hex(),
        signature=semnatura.hex(),
        nonce=nonce.hex()
    )
    
    print(f"Succes! Blocul {new_block.index} a fost salvat permanent.")
    
    # 4. Verificăm dacă lanțul din DB este valid
    valid = bc.is_chain_valid()
    print(f"Integritatea bazei de date verificată: {valid}")
