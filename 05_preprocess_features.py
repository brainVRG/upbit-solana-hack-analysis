# step3_2_preprocessing.py
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timezone
import config

def load_data():
    if not os.path.exists(config.RAW_DATA_FILE):
        print(f"[ERROR] {config.RAW_DATA_FILE} not found. Run Step 3-1 first.")
        exit()
    
    df = pd.read_csv(config.RAW_DATA_FILE)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    if df['timestamp'].dt.tz is None:
        df['timestamp'] = df['timestamp'].dt.tz_localize(timezone.utc)
    
    return df

def apply_pricing(df):
    if not os.path.exists(config.PRICE_FILE):
        print(f"[ERROR] Price file {config.PRICE_FILE} not found.")
        return df
        
    with open(config.PRICE_FILE, 'r') as f:
        prices = json.load(f)
        
    # Map symbols
    def get_symbol(mint):
        if mint == "SOL": return "SOL"
        if mint in config.TOKEN_INFO:
            return config.TOKEN_INFO[mint]['symbol']
        return "OTHERS"

    df['token_symbol'] = df['token_mint'].apply(get_symbol)
    
    # Filter again just in case (remove OTHERS and USDT if present)
    df = df[~df['token_symbol'].isin(["OTHERS", "USDT"])].copy()
    
    # Calculate USD
    df['price'] = df['token_symbol'].map(prices).fillna(0.0)
    df['amount_usd'] = df['amount'] * df['price']
    
    return df

def extract_graph_features(df):
    print("[INFO] Extracting dynamic graph features...")
    df = df.sort_values("timestamp").reset_index(drop=True)
    
    node_state = {}
    
    def get_state(addr, ts):
        if addr not in node_state:
            node_state[addr] = {
                'degree_out': 0, 'degree_in': 0,
                'volume_out_usd': 0.0, 'volume_in_usd': 0.0,
                'last_tx_ts': None, 'unique_peers': set()
            }
        s = node_state[addr]
        delta = 0.0
        if s['last_tx_ts']:
            delta = (ts - s['last_tx_ts']).total_seconds()
        return s, delta

    def update_state(src, dst, amt, ts):
        s = node_state[src]
        s['degree_out'] += 1
        s['volume_out_usd'] += amt
        s['last_tx_ts'] = ts
        s['unique_peers'].add(dst)
        
        t = node_state[dst]
        t['degree_in'] += 1
        t['volume_in_usd'] += amt
        t['last_tx_ts'] = ts
        t['unique_peers'].add(src)

    features = []
    for row in df.itertuples():
        src_s, src_delta = get_state(row.source, row.timestamp)
        dst_s, dst_delta = get_state(row.target, row.timestamp)
        
        features.append({
            'timestamp': row.timestamp,
            'source': row.source,
            'target': row.target,
            'token_symbol': row.token_symbol,
            'amount_usd': row.amount_usd,
            'label_is_hacker': row.label_is_hacker,
            
            # Source Features
            'src_degree_out': src_s['degree_out'],
            'src_time_delta': src_delta,
            'src_volume_out_usd': src_s['volume_out_usd'],
            
            # Target Features
            'dst_degree_in': dst_s['degree_in'],
            'dst_volume_in_usd': dst_s['volume_in_usd'],
            'dst_is_new': 1 if (dst_s['degree_in'] + dst_s['degree_out']) == 0 else 0,
            'dst_time_delta': dst_delta,
            'dst_unique_peers': len(dst_s['unique_peers'])
        })
        
        update_state(row.source, row.target, row.amount_usd, row.timestamp)
        
    return pd.DataFrame(features)

def add_context_features(df):
    print("[INFO] Extracting context features (rolling stats)...")
    # Sort by Source then Time
    df = df.sort_values(['source', 'timestamp']).reset_index(drop=True)
    grouped = df.groupby('source')
    
    # 1. Rolling Time Delta Std (detect macros)
    df['rolling_td_std_5'] = grouped['src_time_delta'].transform(
        lambda x: x.rolling(window=5, min_periods=1).std()
    ).fillna(0)
    
    # 2. Rolling Amount Mean
    df['rolling_amt_mean_5'] = grouped['amount_usd'].transform(
        lambda x: x.rolling(window=5, min_periods=1).mean()
    ).fillna(0)
    
    # 3. Ratio
    df['amount_ratio'] = df['amount_usd'] / (df['rolling_amt_mean_5'] + 1e-9)
    
    return df

if __name__ == "__main__":
    df_raw = load_data()
    print(f"[INFO] Raw data loaded: {len(df_raw)} rows")
    
    df_priced = apply_pricing(df_raw)
    df_graph = extract_graph_features(df_priced)
    df_final = add_context_features(df_graph)
    
    # Split
    train_mask = (df_final['timestamp'] >= config.START_DATE) & (df_final['timestamp'] < config.SPLIT_DATE)
    test_mask = (df_final['timestamp'] >= config.SPLIT_DATE) & (df_final['timestamp'] <= config.END_DATE)
    
    df_train = df_final[train_mask]
    df_test = df_final[test_mask]
    
    print("-" * 40)
    print(f"[RESULT] Train Set: {len(df_train)}")
    print(f"[RESULT] Test Set : {len(df_test)}")
    print("-" * 40)
    
    df_train.to_csv(config.TRAIN_FILE, index=False)
    df_test.to_csv(config.TEST_FILE, index=False)
    print(f"[SUCCESS] Files saved: {config.TRAIN_FILE}, {config.TEST_FILE}")