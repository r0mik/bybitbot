# Configuration file for Bybit Trading Helper Bot
# Modify these values to customize the bot behavior

# Trading Pairs Configuration
TOP_PAIRS = [
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT",
    "ADAUSDT", "DOGEUSDT", "AVAXUSDT", "DOTUSDT", "MATICUSDT",
    "LINKUSDT", "LTCUSDT", "UNIUSDT", "ATOMUSDT", "NEARUSDT",
    "APTUSDT", "OPUSDT", "ARBUSDT", "SUIUSDT", "INJUSDT",
    "FETUSDT", "RENDERUSDT", "FILUSDT", "IMXUSDT", "STXUSDT",
    "TAOUSDT", "WIFUSDT", "PEPEUSDT", "SHIBUSDT", "FLOKIUSDT"
]

# Technical Analysis Settings
RSI_PERIOD = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70
RSI_EXTREME_OVERSOLD = 20
RSI_EXTREME_OVERBOUGHT = 80

MOVING_AVERAGE_PERIODS = [7, 20, 50, 200]
VOLATILITY_PERIOD = 20

# Signal Generation Settings
CONFIDENCE_WEIGHTS = {
    "trend_strong": 30,
    "trend_normal": 20,
    "rsi_extreme": 25,
    "rsi_normal": 20,
    "rsi_neutral": 10,
    "momentum": 5
}

# Bot Parameter Defaults
DEFAULT_BOT_PARAMS = {
    "grid_spacing": "0.5%",
    "take_profit": "1.0%",
    "stop_loss": "2.0%",
    "position_size": "SMALL",
    "timeframe": "15m",
    "max_positions": 5
}

# Volatility Thresholds
VOLATILITY_THRESHOLDS = {
    "low": 0.01,      # 1%
    "medium": 0.02,   # 2%
    "high": 0.03      # 3%
}

# Risk Management
RISK_SETTINGS = {
    "max_position_size": "LARGE",
    "min_position_size": "VERY_SMALL",
    "max_open_positions": 8,
    "min_open_positions": 3
}

# API Settings
API_SETTINGS = {
    "base_url": "https://api.bybit.com",
    "rate_limit_delay": 0.1,  # seconds between requests
    "monitoring_delay": 1.0,  # seconds between coin analyses
    "default_interval": 300    # default monitoring interval in seconds
}

# Monitoring Settings
MONITORING_SETTINGS = {
    "default_symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT"],
    "update_interval": 300,  # 5 minutes
    "max_symbols": 10
}

# Backtesting Settings
BACKTEST_SETTINGS = {
    "default_strategy": "GRID",
    "default_period": 30,  # days
    "initial_balance": 10000,  # USD
    "min_position_size": 1000,  # USD
    "grid_levels": [0.98, 0.99, 1.0, 1.01, 1.02]  # 1% spacing
}

# Portfolio Settings
PORTFOLIO_SETTINGS = {
    "rebalancing_threshold": 5.0,  # 5% deviation triggers rebalancing
    "sector_categories": {
        "MAJOR_CRYPTO": ["BTC", "ETH"],
        "STABLECOIN": ["USDT", "USDC", "BUSD"],
        "ALTCOINS": ["SOL", "XRP", "ADA", "DOT"]
    }
}

# Display Settings
DISPLAY_SETTINGS = {
    "price_decimal_places": 4,
    "percentage_decimal_places": 2,
    "volume_decimal_places": 0,
    "show_confidence": True,
    "show_risk_level": True,
    "show_bot_params": True
}
