import requests
import json
import time
import random
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Optional

# ==========================================
# Logging Configuration
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# ==========================================
# Configuration & Constants
# ==========================================
# [Target Time Logic]
# Event Time: 2025-11-26 19:40 UTC
# Selected Time: 19:00 UTC (Pre-incident stable price)
# Reason: 20:00 UTC data might reflect post-hack volatility/dump.
TARGET_DATETIME_UTC = datetime(2025, 11, 26, 19, 0, 0, tzinfo=timezone.utc)
OUTPUT_FILE = "token_prices_2025_utc_1900.json"

COINGECKO_IDS = {
    "SOL": "solana",
    "USDC": "usd-coin",
    "USDT": "tether",
    "JUP": "jupiter-exchange-solana",
    "RAY": "raydium",
    "PYTH": "pyth-network",
    "BONK": "bonk",
    "MEW": "cat-in-a-dogs-world",
    "RENDER": "render-token",
    "JTO": "jito-governance-token",
    "DRIFT": "drift-protocol",
    "ORCA": "orca",
    "LAYER": "solayer",
    "IO": "io",
    "TRUMP": "official-trump",
    "MOODENG": "moo-deng",
    "PENGU": "pudgy-penguins",
    "W": "wormhole",
    "HUMA": "huma-finance",
    "2Z": "doublezero",
    "ACS": "access-protocol",
    "DOOD": "doodles",
    "ME": "magic-eden",
    "SONIC": "sonic-svm",
    "OTHERS": "solana"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "application/json"
}

class PriceFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)

    def _get_unix_timestamp(self, dt: datetime) -> int:
        """Returns UTC UNIX timestamp."""
        return int(dt.timestamp())

    def fetch_price_at_utc(self, symbol: str, cg_id: str, target_dt: datetime) -> float:
        target_ts = self._get_unix_timestamp(target_dt)
        
        # Search Window: +/- 2 hours to safely catch the hourly data point
        from_ts = target_ts - 7200 
        to_ts = target_ts + 7200   
        
        url = f"https://api.coingecko.com/api/v3/coins/{cg_id}/market_chart/range"
        params = {
            "vs_currency": "usd",
            "from": from_ts,
            "to": to_ts
        }

        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                logger.info(f"[{symbol}] Querying UTC Data around {target_dt.strftime('%H:%M')}...")
                response = self.session.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    prices = data.get("prices", [])
                    
                    if not prices:
                        logger.warning(f"[{symbol}] No data in range. Returning 0.0")
                        return 0.0

                    # Find the data point closest to 19:00 UTC
                    closest_price_entry = min(prices, key=lambda x: abs(x[0]/1000 - target_ts))
                    
                    found_ts = closest_price_entry[0] / 1000
                    found_price = closest_price_entry[1]
                    found_dt = datetime.fromtimestamp(found_ts, tz=timezone.utc)
                    
                    # Log the exact time found to verify it's 19:00 range
                    time_diff = (found_ts - target_ts) / 60
                    logger.info(f"[{symbol}] Data Point: {found_dt.strftime('%H:%M')} UTC (Diff: {time_diff:.1f}m) | Price: ${found_price}")
                    
                    return float(found_price)
                
                elif response.status_code == 429:
                    wait_time = 65
                    logger.warning(f"[{symbol}] Rate Limit (429). Cooling down {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                    
                else:
                    logger.error(f"[{symbol}] HTTP {response.status_code}")
                    return 0.0

            except Exception as e:
                logger.error(f"[{symbol}] Error: {e}")
                return 0.0
                
        logger.error(f"[{symbol}] Failed after retries.")
        return 0.0

def main():
    logger.info(f"=== Starting Price Extraction (Target: {TARGET_DATETIME_UTC} UTC) ===")
    
    fetcher = PriceFetcher()
    final_prices: Dict[str, float] = {}
    
    for symbol, cg_id in COINGECKO_IDS.items():
        price = fetcher.fetch_price_at_utc(symbol, cg_id, TARGET_DATETIME_UTC)
        final_prices[symbol] = price
        
        # Rate limit compliance
        sleep_time = random.uniform(3, 7)
        time.sleep(sleep_time)
        
    try:
        with open(OUTPUT_FILE, "w") as f:
            json.dump(final_prices, f, indent=4)
        logger.info(f"Process Completed. Saved to '{OUTPUT_FILE}'.")
    except IOError as e:
        logger.error(f"Save Error: {e}")

if __name__ == "__main__":
    main()