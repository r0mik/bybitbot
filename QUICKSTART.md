# 🚀 Quick Start Guide

Get your Bybit Trading Helper Bot running in 5 minutes!

## ⚡ Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Bot
```bash
python bybit_trading_helper.py
```

### 3. Start Analyzing!
Choose option `1` and enter `BTCUSDT` to analyze Bitcoin.

## 🎯 What You'll Get

- **Real-time market data** from Bybit
- **Trading signals** with confidence scores
- **Bot parameter suggestions** for automated trading
- **Live monitoring** of multiple coins
- **Portfolio analysis** and rebalancing tips

## 🔥 Quick Examples

### Analyze a Coin
```
Choose option (1-6): 1
Enter symbol (e.g., BTCUSDT): ETHUSDT
```

### Get Market Overview
```
Choose option (1-6): 2
```

### Monitor Live
```
Choose option (1-6): 3
Enter symbols: BTCUSDT,ETHUSDT,SOLUSDT
```

## 📊 Understanding the Output

### Trading Signals
- **STRONG_BUY/SELL**: High confidence (70-100)
- **BUY/SELL**: Medium confidence (40-69)  
- **HOLD**: Low confidence (< 40)

### Bot Parameters
- **Grid Spacing**: Distance between buy/sell orders
- **Take Profit**: When to close profitable positions
- **Stop Loss**: When to cut losses
- **Position Size**: How much to invest per trade

## ⚠️ Important Notes

- **No API keys needed** - uses public data only
- **Rate limited** - built-in delays prevent API issues
- **Educational tool** - not financial advice
- **Test first** - always backtest strategies

## 🆘 Need Help?

- Check the full [README.md](README.md) for detailed documentation
- Run `python test_bot.py` to verify everything works
- Ensure stable internet connection

---

**Ready to start trading smarter? 🎉**
