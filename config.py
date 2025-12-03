# config.py
import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

# Load Environment Variables
load_dotenv()
API_KEY = os.getenv("HELIUS_API_KEY")

# Files
VICTIM_FILE = "victim_wallets_final.json"
PRICE_FILE = "token_prices_2025_utc_1900.json"
RAW_DATA_FILE = "raw_transactions_edges.csv"
TRAIN_FILE = "dataset_train.csv"
TEST_FILE = "dataset_test.csv"
PLOT_DIR = "plots"

# Time Settings
# Split Date: Nov 26, 07:00 UTC
SPLIT_DATE = datetime(2025, 11, 26, 7, 0, 0, tzinfo=timezone.utc)
START_DATE = SPLIT_DATE - timedelta(days=7)  # Nov 19, 07:00 UTC
END_DATE = datetime(2025, 11, 26, 20, 30, 0, tzinfo=timezone.utc)

START_TIMESTAMP = START_DATE.timestamp()
END_TIMESTAMP = END_DATE.timestamp()

# Upbit Hot Wallets (Known)
UPBIT_WALLETS = [
    "555oNTKdRECgyLn8fBvySoN6hXMCszFq1Y4oea9p3ZFB", "FH9iLV5Z8EUEDMnW6CzUPkpDhWJCsHqJ5N4W23njNsUo",
    "ExB8m6GpZ7hg8NjSDDoEsg6U4XSvWUVD3wLfTLd51xXY", "BJGyq6BDtn4KXrGr1yfBuCXyxToP6CWfA4sYRyDPSEq4",
    "FQz71kJA22skWHLkuWcdDKjRZH3sKGLtSprRMwbMfMW5", "FfNbZZSMzNvJTwC33NT2fi61vQJ5YUvREfukvVyYTQab",
    "8jjpnSUhm5UYghznhcdkwwEUfyke6z5TchHEtUUgW8hX", "2YERiDP8JqbmKDDUhPQtEfWozafQm1cdwi6KrmYo2app",
    "6VGNcrNuhwCwWZDQoA9QoyJxKtb4FEGLnieScUnLbeKJ", "6mearRPb9Bma9Ad9wCKnGtVbTeqDyZQ6PPxDRpBUNDjU",
    "3jn81xbBK95zf5A1K4jRMzTicWxKM6X8BzYWzhPtFjuF", "Ahgd7ZczsP6XcWuhsF1Hn7i9W31uHMMPkmffrALL7ers",
    "2nE99H3e9gfbxKaGodnTwixMgZwgTtKg45aoCFwdEfJS", "A5QtrjyeJLZ62HqSZAmiqAboiBJZX3eQbCe4QSLBGXXN",
    "836euAuAeEWdjHFZ87vKhR6n4Vu1V22yMvj1MyzCdVU3", "2kmT6TAgwy2aPt4wtiSmmosyTZ8kVRSXwXxtbgJ8QfLM",
    "7mhcgF1DVsj5iv4CxZDgp51H6MBBwqamsH1KnqXhSRc5", "WR87TKyUfMDzGojFvRxq2f1xf7Jcgkvoc7Z2tDVLHdY"
]

# Token Map (USDT removed as requested)
TOKEN_INFO = {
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
    "4eDf52YYzL6i6gbZ6FXqrLUPXbtP61f1gPSFM66M4XHe": {"symbol": "SOON", "decimals": 9}
}

# Explicitly ignore USDT Mint
IGNORE_MINTS = [
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB" # USDT
]