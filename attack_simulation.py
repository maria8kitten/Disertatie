import sqlite3
import os

def simulate_tampering():
    # Calea confirmată de tine
    db_path = 'instance/voting.db'
    
    if not os.path.exists(db_path):
        print(f"[!] Eroare: Nu găsesc baza de date la {db_path}")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print("--- Simulare Atac: Modificare Vot în tabelul 'blockchain' ---")
        
        # Date false pentru a corupe blocul
        new_data = "VOT_MODIFICAT_ILEGAL_SQL"
        
        # Folosim [index] pentru că este cuvânt rezervat în SQL
        # Atacăm blocul cu indexul 1 (al doilea bloc din lanț)
        cursor.execute("UPDATE blockchain SET encrypted_data = ? WHERE [index] = 1", (new_data,))
        
        if cursor.rowcount == 0:
            print("[!] Atac eșuat: Blocul 1 nu există. Trebuie să votezi de cel puțin 2 ori în aplicație înainte!")
        else:
            conn.commit()
            print("\n[OK] ATAC REUȘIT: Datele au fost alterate direct în baza de date.")
            print("[?] Acum mergi în browser la http://127.0.0.1:5000/audit și dă REFRESH.")
            
        conn.close()
    except Exception as e:
        print(f"[!] Eroare la execuția atacului: {e}")

if __name__ == "__main__":
    simulate_tampering()
