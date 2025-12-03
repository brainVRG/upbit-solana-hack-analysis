import subprocess
import sys

def run_step(script_name):
    print(f"\n[PIPELINE] Running {script_name}...")
    try:
        # Run Python Script
        subprocess.run([sys.executable, script_name], check=True)
    except subprocess.CalledProcessError:
        print(f"[ERROR] {script_name} 실행 중 오류 발생!")
        sys.exit(1)

if __name__ == "__main__":
    print("=== Start Forensic Analysis Pipeline ===")
    
    scripts = [
        "01_fetch_prices.py", #Fetching Historical Token Prices
        "02_identify_victims.py", #Identifying Victim Wallets
        "03_generate_report.py",      # Generating Forensic Visualizations
        "04_collect_data.py", # Collecting Transaction Data (Graph Edges)
        "05_preprocess_features.py",   #Preprocessing & Feature Engineering
        "06_train_autoencoder.py", #Training AutoEncoder Model
        "07_train_gnn.py"       # Training GNN Model
    ]
    
    for script in scripts:
        run_step(script)
        
    print("\n=== All Tasks Completed Successfully ===")