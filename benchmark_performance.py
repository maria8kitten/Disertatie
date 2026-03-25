import time
import csv
from crypto_utils import encrypt_aes, generate_voter_keys, sign_data
from cryptography.hazmat.primitives import serialization

def run_benchmark(iterations=100):
    AES_KEY = b'\x01'*32
    results = []

    print(f"--- Pornire Benchmark: {iterations} operațiuni hibride ---")

    for i in range(iterations):
        start_time = time.perf_counter()

        # 1. Măsurăm Generare Chei ECDSA
        priv_key, pub_key = generate_voter_keys()
        
        # 2. Măsurăm Criptare AES-GCM
        enc_data = encrypt_aes("Candidat A", AES_KEY)
        
        # 3. Măsurăm Semnătura Digitală
        signature = sign_data(priv_key, "Candidat A")

        end_time = time.perf_counter()
        duration_ms = (end_time - start_time) * 1000
        results.append(duration_ms)

    avg_time = sum(results) / len(results)
    
    # Salvăm rezultatele pentru capitolul 6 din lucrare
    with open('performance_results.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Iteratie', 'Timp_Procesare_ms'])
        for idx, val in enumerate(results):
            writer.writerow([idx, val])

    print(f"\n[OK] Benchmark finalizat!")
    print(f"[*] Timp mediu per vot (Hibrid): {avg_time:.2f} ms")
    print(f"[*] Datele au fost salvate în 'performance_results.csv'")

if __name__ == "__main__":
    run_benchmark()
