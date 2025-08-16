# Configuration file for Token Analytics Bot

# API Configuration
API_URL = "https://api.dexscreener.com/token-profiles/latest/v1"
REQUEST_TIMEOUT = 30  # seconds

# Monitoring Configuration
FETCH_INTERVAL_MINUTES = 5  # How often to fetch data
CHAIN_ID = None  # Set to specific chain ID (e.g., "ethereum", "bsc", "polygon") or None for all chains

# Logging Configuration
LOG_DIR = "logs"
LOG_ROTATION = "1 day"  # How often to rotate log files
LOG_RETENTION = "30 days"  # How long to keep log files

# Available Chain IDs (examples)
SUPPORTED_CHAINS = {
    "ethereum": "Ethereum",
    "bsc": "Binance Smart Chain", 
    "polygon": "Polygon",
    "arbitrum": "Arbitrum",
    "optimism": "Optimism",
    "avalanche": "Avalanche",
    "fantom": "Fantom",
    "cronos": "Cronos",
    "solana": "Solana"
}

# Analytics Configuration
TRACK_HOURLY_STATS = True
TRACK_DAILY_STATS = True
SAVE_RAW_DATA = True
SAVE_PROCESSED_CSV = True
GENERATE_ANALYTICS_REPORTS = True

