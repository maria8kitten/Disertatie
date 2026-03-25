from flask import Flask, render_template, request, redirect, session, flash, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
# Importurile tale de criptografie (asigură-te că fișierele sunt în același folder)
from crypto_utils import encrypt_aes, generate_voter_keys, sign_data, decrypt_aes
from blockchain_engine import Block, create_genesis_block
from cryptography.hazmat.primitives import serialization

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///voting.db'
app.config['SECRET_KEY'] = 'proiect_master_etti_2026_securizat'
db = SQLAlchemy(app)

# Cheia Master AES (pentru decriptarea urnei)
AES_KEY = b'\x01' * 32 

# --- MODELE BAZĂ DE DATE ---

class Blockchain(db.Model):
    index = db.Column(db.Integer, primary_key=True)
    voter_id_hash = db.Column(db.String(100), unique=True)
    previous_hash = db.Column(db.String(64))
    timestamp = db.Column(db.String(50))
    encrypted_data = db.Column(db.LargeBinary)
    signature = db.Column(db.LargeBinary)
    public_key = db.Column(db.LargeBinary)
    current_hash = db.Column(db.String(64))

class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nume = db.Column(db.String(100))
    prenume = db.Column(db.String(100))
    cnp = db.Column(db.String(13), unique=True)
    data_nasterii = db.Column(db.String(20))
    adresa = db.Column(db.String(200))

# --- DATE ADMIN PREDEFINITE ---
ADMIN_USER = "admin"
ADMIN_PASS = "proiect2026"

# --- RUTE GENERALE ---

@app.route('/')
def index():
    return render_template('home.html')

# --- LOGICA ADMINISTRATOR ---

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == ADMIN_USER and request.form['password'] == ADMIN_PASS:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        flash("Date de acces incorecte!")
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'): return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

# 1. Management Candidați
@app.route('/admin/candidates')
def admin_candidates():
    if not session.get('admin_logged_in'): return redirect(url_for('admin_login'))
    all_candidates = Candidate.query.all()
    return render_template('admin_candidates.html', candidates=all_candidates)

@app.route('/add_candidate', methods=['POST'])
def add_candidate():
    if session.get('admin_logged_in'):
        new_c = Candidate(
            nume=request.form['nume'],
            prenume=request.form['prenume'],
            cnp=request.form['cnp'],
            data_nasterii=request.form['data_nasterii'],
            adresa=request.form['adresa']
        )
        db.session.add(new_c)
        db.session.commit()
    return redirect(url_for('admin_candidates'))

@app.route('/delete_candidate/<int:id>')
def delete_candidate(id):
    if session.get('admin_logged_in'):
        c = Candidate.query.get(id)
        db.session.delete(c)
        db.session.commit()
    return redirect(url_for('admin_candidates'))

# 2. Meniu Votanți (Cine a votat)
@app.route('/admin/voters')
def admin_voters():
    if not session.get('admin_logged_in'): return redirect(url_for('admin_login'))
    voters = Blockchain.query.filter(Blockchain.index > 0).all()
    return render_template('admin_voters.html', voters=voters)

# 3. Analiză Fraudă
@app.route('/admin/fraud_analysis')
def fraud_analysis():
    if not session.get('admin_logged_in'): return redirect(url_for('admin_login'))
    chain = Blockchain.query.order_by(Blockchain.index).all()
    issues = []
    # Verificăm integritatea hash-urilor
    for i in range(1, len(chain)):
        if chain[i].previous_hash != chain[i-1].current_hash:
            issues.append(f"ALERTA: Blocul {i} are hash-ul anterior invalid!")
    return render_template('admin_fraud.html', issues=issues, total_blocks=len(chain))

# 4. Meniu Alegeri (Rezultate)
@app.route('/results')
def results():
    chain = Blockchain.query.all()
    votes_count = {}
    for block in chain:
        if block.index == 0: continue
        try:
            decrypted = decrypt_aes(block.encrypted_data, AES_KEY)
            votes_count[decrypted] = votes_count.get(decrypted, 0) + 1
        except: pass
    return render_template('results.html', votes=votes_count)

# --- LOGICA ALEGĂTOR ---

@app.route('/vote_access', methods=['POST'])
def vote_access():
    voter_id = request.form['voter_id']
    if Blockchain.query.filter_by(voter_id_hash=voter_id).first():
        return render_template('error_voted.html', voter_id=voter_id)
    session['voter_id'] = voter_id
    return redirect(url_for('voter_portal'))

@app.route('/voter_portal')
def voter_portal():
    if 'voter_id' not in session: return redirect(url_for('index'))
    candidates = Candidate.query.all()
    return render_template('voter_portal.html', candidates=candidates)

@app.route('/vote', methods=['POST'])
def vote():
    if 'voter_id' not in session: return redirect(url_for('index'))
    
    voter_id = session['voter_id']
    cand_name = request.form['candidate']
    
    # Criptografie
    priv_key, pub_key = generate_voter_keys()
    pub_pem = pub_key.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    enc_vote = encrypt_aes(cand_name, AES_KEY)
    sig = sign_data(priv_key, cand_name)

    last_block = Blockchain.query.order_by(Blockchain.index.desc()).first()
    
    # Creăm obiectul bloc pentru a calcula hash-ul corect
    new_b_obj = Block(last_block.index + 1, last_block.current_hash, str(datetime.now()), enc_vote, sig, pub_pem)
    
    db_entry = Blockchain(
        index=new_b_obj.index,
        voter_id_hash=voter_id,
        previous_hash=new_b_obj.previous_hash,
        timestamp=new_b_obj.timestamp,
        encrypted_data=enc_vote,
        signature=sig,
        public_key=pub_pem,
        current_hash=new_b_obj.compute_hash()
    )
    db.session.add(db_entry)
    db.session.commit()
    session.pop('voter_id', None)
    return render_template('confirmation.html', vote_hash=db_entry.current_hash)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not Blockchain.query.first():
            gen = create_genesis_block()
            db.session.add(Blockchain(index=0, voter_id_hash="GENESIS", previous_hash="0", 
                                     timestamp=gen.timestamp, encrypted_data=gen.encrypted_data, 
                                     signature=gen.signature, public_key=gen.public_key, 
                                     current_hash=gen.compute_hash()))
            db.session.commit()
    app.run(debug=True)
