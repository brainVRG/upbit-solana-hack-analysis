# step3_1_data_collection.py
import requests
import pandas as pd
import time
import os
import json
from datetime import datetime, timezone
import config
from hacker_loader import get_hacker_addresses

def get_token_decimals(mint):
    if mint in config.TOKEN_INFO:
        return config.TOKEN_INFO[mint]['decimals']
    return 6

def fetch_wallet_edges(wallet, hacker_set):
    url = f"https://api.helius.xyz/v0/addresses/{wallet}/transactions"
    edges = []
    last_sig = None
    
    print(f"[INFO] Fetching: {wallet[:6]}...", end="", flush=True)
    
    while True:
        params = {"api-key": config.API_KEY, "limit": 100}
        if last_sig: params["before"] = last_sig
            
        try:
            resp = requests.get(url, params=params)
            if resp.status_code == 429:
                time.sleep(1)
                continue
            if resp.status_code != 200:
                print(f" Err: {resp.status_code}", end=" ")
                time.sleep(2)
                continue
            
            batch = resp.json()
            if not batch: break
            
        except Exception as e:
            print(f" Exc: {e}")
            break
            
        stop = False
        for tx in batch:
            ts = tx.get("timestamp", 0)
            
            # Time Filtering
            if ts > config.END_TIMESTAMP:
                continue
            if ts < config.START_TIMESTAMP:
                stop = True
                break
                
            if tx.get("transactionError"): continue
            
            ts_dt = datetime.fromtimestamp(ts, tz=timezone.utc)
            signature = tx.get("signature")
            
            # 1. Native SOL
            for t in tx.get("nativeTransfers", []):
                if t.get("fromUserAccount") == wallet:
                    amt = t.get("amount", 0) / 1e9
                    target = t.get("toUserAccount")
                    edges.append({
                        "timestamp": ts_dt,
                        "signature": signature,
                        "source": wallet,
                        "target": target,
                        "token_mint": "SOL",
                        "amount": float(amt),
                        "label_is_hacker": 1 if target in hacker_set else 0
                    })

            # 2. SPL Token
            for t in tx.get("tokenTransfers", []):
                sender = t.get("fromUserAccount")
                receiver = t.get("toUserAccount")
                mint = t.get("mint")

                # Filter: Skip USDT and ignored mints
                if mint in config.IGNORE_MINTS:
                    continue
                
                # Filter: Outgoing only
                if sender == wallet or (receiver != wallet and sender == wallet):
                    raw_val = t.get("tokenAmount", 0)
                    try:
                        amt = float(raw_val)
                    except:
                        amt = 0.0
                    
                    decimals = get_token_decimals(mint)
                    if amt > 1e12: 
                        amt = amt / (10 ** decimals)
                    
                    edges.append({
                        "timestamp": ts_dt,
                        "signature": signature,
                        "source": wallet,
                        "target": receiver,
                        "token_mint": mint,
                        "amount": float(amt),
                        "label_is_hacker": 1 if receiver in hacker_set else 0
                    })
        
        if batch: last_sig = batch[-1].get("signature")
        if stop: break
        time.sleep(0.1)
    
    print(f" Done ({len(edges)} txs)")
    return edges

if __name__ == "__main__":
    if not config.API_KEY:
        print("[ERROR] API Key not found in .env")
        exit()

    # Load targets
    hacker_addresses = get_hacker_addresses()
    print(f"[INFO] Loaded {len(hacker_addresses)} hacker addresses.")

    victim_wallets = []
    if os.path.exists(config.VICTIM_FILE):
        with open(config.VICTIM_FILE, "r") as f:
            victim_wallets = json.load(f)
        print(f"[INFO] Loaded {len(victim_wallets)} victim wallets from file.")
    else:
        print(f"[WARN] {config.VICTIM_FILE} not found. Ensure Step 2 is complete.")

    # Merge Sets
    set_upbit = set(config.UPBIT_WALLETS)
    set_victim = set(victim_wallets)
    target_wallets = list(set_upbit | set_victim)
    
    print(f"[INFO] Total unique wallets to scrape: {len(target_wallets)}")

    all_edges = []
    for i, w in enumerate(target_wallets):
        print(f"[{i+1}/{len(target_wallets)}]", end=" ")
        edges = fetch_wallet_edges(w, hacker_addresses)
        all_edges.extend(edges)

    if all_edges:
        df = pd.DataFrame(all_edges)
        df.to_csv(config.RAW_DATA_FILE, index=False)
        print(f"[SUCCESS] Saved {len(df)} transactions to {config.RAW_DATA_FILE}")
    else:
        print("[ERROR] No transactions found.")