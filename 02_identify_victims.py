import requests
import time
import json
import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from dotenv import load_dotenv
from typing import List, Dict, Optional, Tuple, Any

# Local module import
from hacker_loader import get_hacker_addresses

# ==========================================
# 0. Configuration & Constants
# ==========================================
load_dotenv()
API_KEY = os.getenv("HELIUS_API_KEY")

# [Timestamp Configuration]
# Event Time: 2025-11-26 18:00:00 UTC
HACK_START_DT = datetime(2025, 11, 26, 18, 0, 0, tzinfo=timezone.utc)
HACK_TIMESTAMP = HACK_START_DT.timestamp()

# [File Names - Preserved for Compatibility]
PRICE_FILE = "token_prices_2025_utc_1900.json"
OUTPUT_CSV = "victim_analysis_stats.csv"
OUTPUT_JSON = "victim_wallets_final.json"

# [Thresholds]
# Increased from 1.0 to 50.0 to filter out account creation costs/dust
SKIP_THRESHOLD_USD = 50.0       
RENT_MIN, RENT_MAX = 0.002, 0.0025  # Standard Solana rent exemption range

# ==========================================
# 1. Initialization
# ==========================================
if not os.path.exists(PRICE_FILE):
    print(f"[FATAL] Price file '{PRICE_FILE}' not found. Cannot proceed.")
    sys.exit(1)

with open(PRICE_FILE, "r") as f:
    PRICES = json.load(f)

HACKERS = get_hacker_addresses()

# Token Metadata Mapping
TOKEN_MAP = {
    "SOL": {"symbol": "SOL", "decimals": 9}, 
    "So11111111111111111111111111111111111111112": {"symbol": "SOL", "decimals": 9},
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": {"symbol": "USDC", "decimals": 6},
    "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN": {"symbol": "JUP", "decimals": 6},
    "4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R": {"symbol": "RAY", "decimals": 6},
    "HZ1JovNiVvGrGNiiYvEozEVgZ58xaU3RKwX8eACQBCt3": {"symbol": "PYTH", "decimals": 6},
    "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263": {"symbol": "BONK", "decimals": 5},
    "MEW1gQWJ3nEXg2qgERiKu7FAFj79PHvQVREQUzScPP5": {"symbol": "MEW", "decimals": 5},
    "rndrizKT3MK1iimdxRdWabcF7Zg7AR5T4nud4EkHBof": {"symbol": "RENDER", "decimals": 8},
    "jtojtomepa8beP8AuQc6eXt5FriJwfFMwQx2v2f9mCL": {"symbol": "JTO", "decimals": 9},
    "DriFtupJYLTosbwoN8koMbEYSx54aFAVLddWsbksjwg7": {"symbol": "DRIFT", "decimals": 6},
    "orcaEKTdK7LKz57vaAYr9QeNsVEPfiu6QeMU1kektZE": {"symbol": "ORCA", "decimals": 6},
    "LAYER4xPpTCb3QL8S9u41EAhAX7mhBn8Q6xMTwY2Yzc": {"symbol": "LAYER", "decimals": 9},
    "BZLbGTNCSFfoth2GYDtwr7e4imWzpR5jqcUuGEwr646K": {"symbol": "IO", "decimals": 6},
    "6p6xgHyF7AeE6TZkSmFsko444wqoP15icUSqi2jfGiPN": {"symbol": "TRUMP", "decimals": 6},
    "ED5nyyWEzpPPiWimP8vYm7sD7TD3LAt3Q3gRTWHzPJBY": {"symbol": "MOODENG", "decimals": 6},
    "2zMMhcVQEXDtdE6vsFS7S7D5oUodfJHE8vd1gnBouauv": {"symbol": "PENGU", "decimals": 6},
    "85VBFQZC9TZkfaptBWjvUw7YbZjy52A6mjtPGjstQAmQ": {"symbol": "W", "decimals": 6},
    "HUMA1821qVDKta3u2ovmfDQeW2fSQouSKE8fkF44wvGw": {"symbol": "HUMA", "decimals": 6},
    "J6pQQ3FAcJQeWPPGppWRb4nM8jU3wLyYbRrLh7feMfvd": {"symbol": "2Z", "decimals": 8},
    "5MAYDfq5yxtudAhtfyuMBuHZjgAbaS9tbEyEQYAhDS5y": {"symbol": "ACS", "decimals": 6},
    "DvjbEsdca43oQcw2h3HW1CT7N3x5vRcr3QrvTUHnXvgV": {"symbol": "DOOD", "decimals": 9},
    "MEFNBXixkEbait3xn9bkm8WsJzXtVsaJEn4c8Sam21u": {"symbol": "ME", "decimals": 6},
    "SonicxvLud67EceaEzCLRnMTBqzYUUYNr93DBkBdDES": {"symbol": "SONIC", "decimals": 9},
    "4eDf52YYzL6i6gbZ6FXqrLUPXbtP61f1gPSFM66M4XHe": {"symbol": "SOON", "decimals": 9},
}

# ==========================================
# 2. Helper Functions
# ==========================================
def get_token_info(mint: str) -> Tuple[str, int]:
    if mint is None or mint == "So11111111111111111111111111111111111111112":
        return "SOL", 9
    token_data = TOKEN_MAP.get(mint)
    if token_data:
        return token_data['symbol'], token_data['decimals']
    return "UNKNOWN_TOKEN", 6

def calculate_usd_value(symbol: str, amount: float) -> Tuple[float, float]:
    price = PRICES.get(symbol, 0.0)
    return amount * price, price

def request_with_retry(url: str, params: Dict, max_retries: int = 5) -> Optional[Any]:
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params)
            if resp.status_code == 200:
                return resp.json()
            elif resp.status_code == 429:
                wait_time = (attempt + 1) * 2
                print(f"[WARN] Rate limit (429). Pausing for {wait_time}s...", end="\r")
                time.sleep(wait_time)
                continue
            else:
                print(f"[ERR] HTTP {resp.status_code} on attempt {attempt+1}")
                time.sleep(1)
        except Exception as e:
            print(f"[EXC] Error: {str(e)}")
            time.sleep(1)
    return None

def fetch_transaction_history(target_address: str) -> List[Dict]:
    """Fetches transactions via Helius API with pagination."""
    all_txs = []
    last_signature = None
    url = f"https://api.helius.xyz/v0/addresses/{target_address}/transactions"
    MAX_PAGES = 50 
    
    page = 0
    while page < MAX_PAGES:
        params = {"api-key": API_KEY, "limit": 100}
        if last_signature:
            params["before"] = last_signature
            
        batch = request_with_retry(url, params)
        if not isinstance(batch, list) or not batch:
            break
            
        all_txs.extend(batch)
        
        last_tx = batch[-1]
        last_ts = last_tx.get("timestamp", 0)
        last_signature = last_tx.get("signature")
        
        if last_ts < HACK_TIMESTAMP:
            break
            
        page += 1
        time.sleep(0.1)
            
    return all_txs

# ==========================================
# 3. Main Logic
# ==========================================
def execute_analysis():
    print(f"[INFO] Starting Analysis. Target Wallets: {len(HACKERS)}")
    print(f"[INFO] Reference Time: {HACK_START_DT} (UTC)")
    print(f"[INFO] Filtering transfers below ${SKIP_THRESHOLD_USD:.2f}")
    print("-" * 60)
    
    valid_txs = []
    unique_victims = set()
    
    for idx, hacker_address in enumerate(HACKERS):
        # [Log] Print full address without slicing
        sys.stdout.write(f"[{idx+1}/{len(HACKERS)}] Auditing {hacker_address}... ")
        sys.stdout.flush()
        
        raw_txs = fetch_transaction_history(hacker_address)
        
        relevant_txs = [
            tx for tx in raw_txs 
            if tx.get("timestamp", 0) >= HACK_TIMESTAMP 
            and not tx.get("transactionError")
        ]
        
        if not relevant_txs:
            print("No relevant transactions found.")
            continue

        relevant_txs.sort(key=lambda x: x['timestamp'])
        
        found_funding = False
        
        for tx in relevant_txs:
            ts = tx.get("timestamp")
            ts_iso = datetime.fromtimestamp(ts, tz=timezone.utc).strftime('%H:%M:%S')
            tx_type = tx.get("type", "UNKNOWN")
            
            # Explicitly skip account creation types
            if tx_type in ["CREATE_ACCOUNT", "INIT_ACCOUNT", "OPEN_POSITION"]:
                continue

            candidates = []

            # (A) Native SOL
            for t in tx.get("nativeTransfers", []):
                if t.get("toUserAccount") == hacker_address and t.get("fromUserAccount") != hacker_address:
                    raw_amt = t.get("amount", 0)
                    amount = raw_amt / 1e9
                    val, _ = calculate_usd_value("SOL", amount)
                    if val > 0:
                        candidates.append((t.get("fromUserAccount"), "SOL", amount, val))

            # (B) SPL Token
            for t in tx.get("tokenTransfers", []):
                if t.get("fromUserAccount") != hacker_address:
                    mint = t.get("mint")
                    symbol, decimals = get_token_info(mint)
                    try:
                        amount = float(t.get("tokenAmount", 0))
                    except:
                        amount = 0.0
                    
                    val, _ = calculate_usd_value(symbol, amount)
                    candidates.append((t.get("fromUserAccount"), symbol, amount, val))

            if not candidates:
                continue
            
            # Select max value transfer in the transaction
            best_sender, best_token, best_amt, best_val = max(candidates, key=lambda x: x[3])
            
            # [Logic] Smart Filtering
            # 1. Skip Rent (Standard range)
            if best_token == "SOL" and (RENT_MIN <= best_amt <= RENT_MAX):
                continue
            
            # 2. Skip below Threshold (Stronger filter: < $50)
            if best_val < SKIP_THRESHOLD_USD:
                continue
            
            # [Output] Log to console (Full Addresses)
            if best_sender in HACKERS:
                print(f"INTERNAL TRANSFER | {ts_iso} | Amt: ${best_val:,.2f}")
            else:
                print(f"SOURCE IDENTIFIED | {ts_iso} | {best_sender} | ${best_val:,.2f} ({best_token})")
                unique_victims.add(best_sender)
                
                # [CRITICAL] Schema preserved for downstream compatibility
                valid_txs.append({
                    "hacker": hacker_address,
                    "timestamp": ts,
                    "datetime": datetime.fromtimestamp(ts, tz=timezone.utc),
                    "usd": best_val,
                    "amount": best_amt,
                    "sender": best_sender,
                    "token": best_token,
                    "signature": tx.get("signature")
                })
            
            found_funding = True
            break
        
        if not found_funding:
            print("No significant external funding detected.")

    # ==========================================
    # 4. Save Results
    # ==========================================
    if valid_txs:
        df = pd.DataFrame(valid_txs)
        
        print("\n" + "="*80)
        print("STATISTICS SUMMARY")
        print("="*80)
        
        usd_stats = df['usd'].describe()
        print(f"\n[Valuation]")
        print(f" - Count  : {len(df)}")
        print(f" - Sum    : ${df['usd'].sum():,.2f}")
        print(f" - Mean   : ${usd_stats['mean']:,.2f}")
        print(f" - Median : ${usd_stats['50%']:,.2f}")
        
        print("\n[Top 5 Transfers]")
        df_sorted = df.sort_values(by='usd', ascending=False)
        for _, row in df_sorted.head(5).iterrows():
             print(f" - ${row['usd']:,.2f} ({row['token']}) | {row['datetime'].strftime('%H:%M:%S')} | From: {row['sender']}")

        df.to_csv(OUTPUT_CSV, index=False)
        
        with open(OUTPUT_JSON, "w") as f:
            json.dump(list(unique_victims), f, indent=4)
            
        print(f"\n[SUCCESS] Artifacts Saved:")
        print(f" - CSV : {OUTPUT_CSV}")
        print(f" - JSON: {OUTPUT_JSON}")

    else:
        print("\n[INFO] No data found matching criteria.")

if __name__ == "__main__":
    try:
        execute_analysis()
    except KeyboardInterrupt:
        print("\n[INFO] Aborted by user.")
        sys.exit(0)