# Bybit Trading Helper

A comprehensive Python tool for analyzing cryptocurrency markets on Bybit exchange and providing real-time trading insights for automated trading bots.

## 🚀 Features

- **Real-time Market Analysis**: Live price data, technical indicators, and market trends
- **Trading Signal Generation**: RSI-based buy/sell signals with trend analysis
- **Bot Parameter Optimization**: Automated suggestions for grid trading, scalping strategies
- **Live Monitoring**: Continuous monitoring of multiple trading pairs
- **Risk Assessment**: Volatility analysis and risk level classification
- **Market Overview**: Quick snapshot of top performing cryptocurrency pairs

## 📊 Technical Indicators

### Implemented Indicators:
- **RSI (Relative Strength Index)**: 14-period RSI for overbought/oversold conditions
- **Moving Averages**: 7, 20, and 50-period simple moving averages
- **Volatility Analysis**: Standard deviation-based volatility measurement
- **Volume Analysis**: 24-hour volume and average volume comparison
- **Price Momentum**: 24-hour price change analysis

### Signal Generation:
- **Oversold (RSI < 30)**: BUY signal generated
- **Overbought (RSI > 70)**: SELL signal generated
- **Trend Detection**: Bullish when price > MA7 > MA20, Bearish when price < MA7 < MA20
- **Risk Assessment**: High/Medium/Low based on volatility percentage

## 🎯 Signal Generation Deep Dive

### How Trading Signals Are Generated

The helper uses a multi-layered approach combining technical indicators to generate reliable trading signals:

#### 1. RSI-Based Signals (Primary)
```python
# RSI Calculation (14-period)
def calculate_rsi(prices, period=14):
    gains = [max(prices[i] - prices[i-1], 0) for i in range(1, len(prices))]
    losses = [max(prices[i-1] - prices[i], 0) for i in range(1, len(prices))]
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
```

**Signal Rules:**
- **RSI < 30**: `OVERSOLD` → **BUY Signal**
  - Asset is likely undervalued, potential bounce expected
  - Confirmation: Check if price is near support levels
- **RSI > 70**: `OVERBOUGHT` → **SELL Signal**  
  - Asset is likely overvalued, potential correction expected
  - Confirmation: Look for bearish divergence patterns
- **30 ≤ RSI ≤ 70**: `NEUTRAL` → **HOLD Signal**
  - No extreme conditions, maintain current positions

#### 2. Trend Analysis (Secondary)
```python
# Moving Average Trend Detection
def detect_trend(current_price, ma7, ma20, ma50):
    if current_price > ma7 > ma20:
        return "BULLISH"
    elif current_price < ma7 < ma20:
        return "BEARISH"
    else:
        return "NEUTRAL"
```

**Trend Confirmation:**
- **BULLISH**: Price above short-term MA, MAs in ascending order
  - Strengthens BUY signals, weakens SELL signals
  - Suggests upward momentum continuation
- **BEARISH**: Price below short-term MA, MAs in descending order
  - Strengthens SELL signals, weakens BUY signals  
  - Suggests downward momentum continuation
- **NEUTRAL**: Mixed signals, sideways movement
  - Grid trading opportunities, range-bound strategies

#### 3. Volatility Analysis (Risk Assessment)
```python
# Volatility Calculation
def calculate_volatility(prices, period=20):
    recent_prices = prices[-period:]
    volatility = statistics.stdev(recent_prices)
    volatility_percentage = (volatility / current_price) * 100
    
    if volatility_percentage > 3.0:
        return "HIGH"
    elif volatility_percentage < 1.0:
        return "LOW" 
    else:
        return "MEDIUM"
```

**Risk Adjustments:**
- **HIGH Volatility (>3%)**: 
  - Reduce position sizes
  - Wider stop losses (3%+)
  - Consider scalping strategies
- **MEDIUM Volatility (1-3%)**:
  - Standard position sizes
  - Normal stop losses (2%)
  - Grid trading suitable
- **LOW Volatility (<1%)**:
  - Larger position sizes possible
  - Tighter stop losses (1.5%)
  - Range trading strategies

#### 4. Momentum Confirmation
```python
# Price Momentum Analysis
def analyze_momentum(price_change_24h):
    if abs(price_change_24h) > 5:
        return "STRONG"
    elif abs(price_change_24h) > 2:
        return "MODERATE"
    else:
        return "WEAK"
```

**Momentum Signals:**
- **Strong Positive (+5%+)**: Confirms bullish signals, potential continuation
- **Strong Negative (-5%+)**: Confirms bearish signals, potential further decline
- **Moderate (2-5%)**: Normal market movement, standard signals apply
- **Weak (<2%)**: Low momentum, range-bound conditions

### 🔄 Signal Combination Logic

#### Multi-Factor Signal Generation:
```python
def generate_final_signal(rsi, trend, volatility, momentum):
    base_signal = get_rsi_signal(rsi)  # Primary signal
    
    # Trend confirmation
    if trend == "BULLISH" and base_signal == "BUY":
        signal_strength = "STRONG BUY"
    elif trend == "BEARISH" and base_signal == "SELL":
        signal_strength = "STRONG SELL"
    
    # Volatility adjustment
    if volatility == "HIGH":
        position_size = "SMALL"
        risk_level = "HIGH"
    
    # Momentum confirmation
    if momentum == "STRONG" and base_signal != "HOLD":
        confidence = "HIGH"
    
    return final_recommendation
```

### 📊 Signal Examples

#### Example 1: Strong Buy Signal
```
SOLUSDT Analysis:
- RSI: 28.5 (OVERSOLD) → Primary: BUY
- Trend: BULLISH (Price > MA7 > MA20) → Confirmation: ✅
- Volatility: 2.1% (MEDIUM) → Risk: MEDIUM
- Momentum: +3.2% (MODERATE) → Support: ✅
Final Signal: STRONG BUY (High Confidence)
```

#### Example 2: Weak Sell Signal
```
BTCUSDT Analysis:
- RSI: 72.1 (OVERBOUGHT) → Primary: SELL
- Trend: NEUTRAL (Mixed MAs) → Confirmation: ⚠️
- Volatility: 1.8% (MEDIUM) → Risk: MEDIUM
- Momentum: -0.8% (WEAK) → Support: ⚠️
Final Signal: WEAK SELL (Low Confidence)
```

#### Example 3: Hold Signal
```
ETHUSDT Analysis:
- RSI: 58.3 (NEUTRAL) → Primary: HOLD
- Trend: BULLISH → Bias: Slight LONG
- Volatility: 0.9% (LOW) → Risk: LOW
- Momentum: +1.1% (WEAK) → Support: ⚠️
Final Signal: HOLD (Monitor for breakout)
```

### 🎛️ Signal Customization

#### Adjusting RSI Thresholds:
```python
# Conservative (fewer signals, higher accuracy)
RSI_OVERSOLD = 25
RSI_OVERBOUGHT = 75

# Aggressive (more signals, lower accuracy)
RSI_OVERSOLD = 35
RSI_OVERBOUGHT = 65
```

#### Custom Signal Combinations:
```python
def custom_signal_generator(self, analysis):
    rsi = analysis['rsi']
    trend = analysis['signals']['trend']
    volume_increase = analysis['volume_24h'] > analysis['avg_volume'] * 1.2
    
    # Custom logic: High volume + RSI extremes
    if rsi < 30 and volume_increase and trend != "BEARISH":
        return "STRONG_BUY"
    elif rsi > 70 and volume_increase and trend != "BULLISH":
        return "STRONG_SELL"
    
    return "STANDARD_SIGNAL"
```

### 📈 Signal Performance Optimization

#### Backtesting Signal Accuracy:
1. **Historical Data Analysis**: Test signals against past price movements
2. **Win Rate Tracking**: Monitor signal success rates
3. **Risk-Adjusted Returns**: Measure profit vs. maximum drawdown
4. **Market Condition Filtering**: Identify optimal market conditions for each signal type

#### Signal Filtering:
- **Volume Confirmation**: Require above-average volume for signal validation
- **Multiple Timeframe**: Confirm signals across 15m, 1h, 4h timeframes
- **Market Structure**: Consider support/resistance levels
- **News Events**: Filter signals during high-impact news releases

### ⚡ Real-Time Signal Updates

The helper continuously monitors and updates signals:

```
🕒 Live Signal Monitoring:
15:30:25 - BTCUSDT: RSI 28.9 → BUY signal generated
15:30:26 - ETHUSDT: RSI 71.2 → SELL signal generated  
15:30:27 - SOLUSDT: Strong momentum detected (+4.2%)
15:30:28 - Market sentiment: BULLISH (6/10 pairs trending up)
```

This multi-layered approach ensures reliable signal generation while providing the flexibility to customize based on your trading style and risk tolerance.

## 🛠 Installation

### Prerequisites:
- Python 3.7 or higher
- Internet connection for API calls

### Setup:
```bash
# Clone or download the project
cd bybot

# Install dependencies
pip install -r requirements.txt

# Run the helper
python3 bybit_trading_helper.py
```

## 💻 Usage

### Interactive Mode:
```bash
python3 bybit_trading_helper.py
```

### Menu Options:

#### 1. Analyze Specific Coin
- Enter any Bybit trading pair (e.g., BTCUSDT, ETHUSDT, SOLUSDT)
- Get comprehensive analysis including:
  - Current price and 24h change
  - RSI value and interpretation
  - Moving averages (MA7, MA20, MA50)
  - Volatility percentage
  - Trading recommendation
  - Suggested bot parameters

**Example Output:**
```
📊 BTCUSDT
Price: $108,721.80 (-1.20%)
RSI: 74.2 | Trend: NEUTRAL | Risk: MEDIUM
Recommendation: SELL
Signals: OVERBOUGHT - Consider SELL
Bot Setup: GRID | Grid: 0.5% | TP: 1.0% | SL: 2.0%

📈 Detailed Analysis:
Volume 24h: $2,458,691,234
Volatility: 1.85%
Moving Averages: MA7=$109,124.45, MA20=$107,892.33
```

#### 2. Market Overview
- Analyzes top 10 trading pairs simultaneously
- Shows market sentiment (BULLISH/BEARISH/NEUTRAL)
- Quick comparison of all major cryptocurrencies

**Example Output:**
```
📊 Market Overview - NEUTRAL
--------------------------------------------------
BTCUSDT: SELL | NEUTRAL | RSI: 74.2 | 24h: -1.20%
ETHUSDT: HOLD | BULLISH | RSI: 58.5 | 24h: +2.45%
SOLUSDT: BUY | BULLISH | RSI: 28.9 | 24h: +5.67%
```

#### 3. Live Monitoring
- Real-time monitoring of selected trading pairs
- Customizable update intervals (default: 5 minutes)
- Perfect for running alongside trading bots

**Setup:**
```
Enter symbols to monitor: BTCUSDT,ETHUSDT,SOLUSDT
Update interval in seconds: 300
```

## 🤖 Bot Parameter Recommendations

The helper automatically suggests optimal parameters for different trading strategies:

### Grid Trading Parameters:
- **Low Volatility (<1%)**: Tight grids (0.3% spacing)
- **Medium Volatility (1-3%)**: Standard grids (0.5% spacing)  
- **High Volatility (>3%)**: Wide grids (1.0% spacing)

### Strategy Selection:
- **GRID**: For sideways markets and low-medium volatility
- **SCALPING**: For high volatility markets with quick movements
- **POSITION**: For strong trending markets

### Risk Management:
- **Position Size**: Automatically adjusted based on volatility
- **Take Profit**: Dynamic based on market conditions (0.8% - 2.0%)
- **Stop Loss**: Risk-adjusted levels (1.5% - 3.0%)
- **Max Positions**: Limited based on risk assessment (3-8 positions)

## 📈 Trading Strategies Supported

### 1. Grid Trading
```
Recommended for: Sideways markets, medium volatility
Parameters: 0.3-1.0% grid spacing, 5-8 max positions
Best pairs: BTCUSDT, ETHUSDT (high liquidity)
```

### 2. Scalping
```
Recommended for: High volatility, quick price movements
Parameters: 1.0%+ grid spacing, 3 max positions
Best pairs: Altcoins with >3% volatility
```

### 3. Trend Following
```
Recommended for: Strong directional movements
Parameters: Bias toward LONG/SHORT, wider stop losses
Best pairs: Trending assets with clear direction
```

## 📊 API Integration

### Bybit Public API Endpoints Used:
- **Ticker Data**: `/v5/market/tickers` - 24h statistics
- **Kline Data**: `/v5/market/kline` - OHLCV candlestick data
- **Rate Limiting**: Built-in delays to respect API limits

### Data Update Frequency:
- **Ticker Data**: Real-time (updated every API call)
- **Technical Indicators**: Based on last 100 candlesticks
- **Volume Analysis**: 24-hour rolling window

## 🔧 Customization

### Adding New Indicators:
```python
def calculate_custom_indicator(self, prices: List[float]) -> float:
    # Your custom indicator logic here
    return indicator_value

# Add to analyze_coin() method
custom_value = self.calculate_custom_indicator(closes)
```

### Modifying Trading Signals:
```python
def generate_trading_signals(self, price, mas, rsi, volatility, price_change):
    # Customize signal logic
    if your_condition:
        signals["recommendation"] = "BUY"
    return signals
```

### Adding New Trading Pairs:
```python
self.top_pairs = [
    "BTCUSDT", "ETHUSDT", "SOLUSDT",  # Add your pairs here
    "ADAUSDT", "DOTUSDT", "LINKUSDT"
]
```

## ⚠️ Risk Warnings

### Important Disclaimers:
1. **No Financial Advice**: This tool provides technical analysis only, not financial advice
2. **Market Risk**: Cryptocurrency trading involves significant risk of loss
3. **API Limits**: Respect Bybit's rate limits to avoid IP blocking
4. **Backtesting**: Always backtest strategies before live trading
5. **Position Sizing**: Never risk more than you can afford to lose

### Recommended Best Practices:
- Start with small position sizes
- Monitor bot performance regularly
- Use stop losses on all positions  
- Diversify across multiple pairs
- Keep detailed trading logs

## 🐛 Troubleshooting

### Common Issues:

#### API Connection Errors:
```bash
# Check internet connection
ping api.bybit.com

# Verify Python requests module
pip install --upgrade requests
```

#### Symbol Not Found:
- Ensure symbol format is correct (e.g., "BTCUSDT" not "BTC/USDT")
- Check if symbol exists on Bybit spot market
- Use uppercase letters only

#### Rate Limiting:
- Built-in delays prevent most rate limit issues
- If blocked, wait 1 minute before retrying
- Consider using longer monitoring intervals

## 📞 Support

### Getting Help:
- Check the troubleshooting section above
- Verify all dependencies are installed correctly
- Ensure stable internet connection
- Review Bybit API documentation for any changes

### Contributing:
This is a standalone helper tool. Feel free to modify and enhance based on your trading needs.

## 📜 License

This project is provided as-is for educational and research purposes. Use at your own risk.

---

**Happy Trading! 🚀📈**

*Remember: This tool helps analyze markets, but successful trading requires discipline, risk management, and continuous learning.*