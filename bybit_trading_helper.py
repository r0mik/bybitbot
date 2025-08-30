#!/usr/bin/env python3
import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import statistics

class BybitTradingHelper:
    def __init__(self):
        self.base_url = "https://api.bybit.com"
        self.top_pairs = [

            
            "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT",
            "ADAUSDT", "DOGEUSDT", "AVAXUSDT", "DOTUSDT", "MATICUSDT",
            "LINKUSDT", "LTCUSDT", "UNIUSDT", "ATOMUSDT", "NEARUSDT",
            "APTUSDT", "OPUSDT", "ARBUSDT", "SUIUSDT", "INJUSDT",
            "FETUSDT", "RENDERUSDT", "FILUSDT", "IMXUSDT", "STXUSDT",
            "TAOUSDT", "WIFUSDT", "PEPEUSDT", "SHIBUSDT", "FLOKIUSDT"
        ]
    
    def get_ticker_data(self, symbol: str = None) -> Dict:
        """Get 24h ticker statistics"""
        url = f"{self.base_url}/v5/market/tickers"
        params = {"category": "spot"}
        if symbol:
            params["symbol"] = symbol
        
        response = requests.get(url, params=params)
        return response.json()
    
    def get_kline_data(self, symbol: str, interval: str = "15", limit: int = 200) -> Dict:
        """Get kline/candlestick data"""
        url = f"{self.base_url}/v5/market/kline"
        params = {
            "category": "spot",
            "symbol": symbol,
            "interval": interval,
            "limit": limit
        }
        
        response = requests.get(url, params=params)
        return response.json()
    
    def calculate_rsi(self, prices: List[float], period: int = 14) -> float:
        """Calculate RSI indicator"""
        if len(prices) < period + 1:
            return 50.0
        
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = [d if d > 0 else 0 for d in deltas]
        losses = [-d if d < 0 else 0 for d in deltas]
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_moving_averages(self, prices: List[float]) -> Dict[str, float]:
        """Calculate various moving averages"""
        ma_periods = [7, 20, 50]
        mas = {}
        
        for period in ma_periods:
            if len(prices) >= period:
                mas[f"MA{period}"] = sum(prices[-period:]) / period
            else:
                mas[f"MA{period}"] = sum(prices) / len(prices) if prices else 0
        
        return mas
    
    def calculate_volatility(self, prices: List[float], period: int = 20) -> float:
        """Calculate price volatility (standard deviation)"""
        if len(prices) < 2:
            return 0.0
        
        recent_prices = prices[-period:] if len(prices) >= period else prices
        return statistics.stdev(recent_prices) if len(recent_prices) > 1 else 0.0
    
    def analyze_coin(self, symbol: str) -> Dict:
        """Comprehensive analysis of a single coin"""
        print(f"Analyzing {symbol}...")
        
        # Get ticker data
        ticker_response = self.get_ticker_data(symbol)
        if ticker_response["retCode"] != 0:
            return {"error": f"Failed to get ticker data for {symbol}"}
        
        ticker = ticker_response["result"]["list"][0]
        
        # Get kline data for technical analysis
        kline_response = self.get_kline_data(symbol, "15", 100)
        if kline_response["retCode"] != 0:
            return {"error": f"Failed to get kline data for {symbol}"}
        
        klines = kline_response["result"]["list"]
        closes = [float(k[4]) for k in klines]  # Close prices
        volumes = [float(k[5]) for k in klines]  # Volumes
        
        # Technical analysis
        rsi = self.calculate_rsi(closes)
        mas = self.calculate_moving_averages(closes)
        volatility = self.calculate_volatility(closes)
        avg_volume = sum(volumes) / len(volumes)
        
        current_price = float(ticker["lastPrice"])
        price_change_24h = float(ticker["price24hPcnt"]) * 100
        volume_24h = float(ticker["volume24h"])
        
        # Trading signals
        signals = self.generate_trading_signals(current_price, mas, rsi, volatility, price_change_24h)
        
        return {
            "symbol": symbol,
            "current_price": current_price,
            "price_change_24h": price_change_24h,
            "volume_24h": volume_24h,
            "rsi": rsi,
            "moving_averages": mas,
            "volatility": volatility,
            "avg_volume": avg_volume,
            "signals": signals,
            "bot_parameters": self.suggest_bot_parameters(signals, volatility, current_price)
        }
    
    def generate_trading_signals(self, price: float, mas: Dict, rsi: float, volatility: float, price_change: float) -> Dict:
        """Generate trading signals based on technical indicators"""
        signals = {
            "trend": "NEUTRAL",
            "strength": "MEDIUM",
            "recommendation": "HOLD",
            "entry_points": [],
            "risk_level": "MEDIUM",
            "confidence": 0
        }
        
        confidence_score = 0
        
        # Trend analysis (30 points)
        if "MA7" in mas and "MA20" in mas and "MA50" in mas:
            if price > mas["MA7"] > mas["MA20"] > mas["MA50"]:
                signals["trend"] = "STRONG_BULLISH"
                confidence_score += 30
            elif price > mas["MA7"] > mas["MA20"]:
                signals["trend"] = "BULLISH"
                confidence_score += 20
            elif price < mas["MA7"] < mas["MA20"] < mas["MA50"]:
                signals["trend"] = "STRONG_BEARISH"
                confidence_score += 30
            elif price < mas["MA7"] < mas["MA20"]:
                signals["trend"] = "BEARISH"
                confidence_score += 20
        
        # RSI signals (25 points)
        if rsi < 20:
            signals["entry_points"].append("EXTREMELY OVERSOLD - Strong BUY signal")
            signals["recommendation"] = "STRONG_BUY"
            confidence_score += 25
        elif rsi < 30:
            signals["entry_points"].append("OVERSOLD - Consider BUY")
            signals["recommendation"] = "BUY"
            confidence_score += 20
        elif rsi > 80:
            signals["entry_points"].append("EXTREMELY OVERBOUGHT - Strong SELL signal")
            signals["recommendation"] = "STRONG_SELL"
            confidence_score += 25
        elif rsi > 70:
            signals["entry_points"].append("OVERBOUGHT - Consider SELL")
            signals["recommendation"] = "SELL"
            confidence_score += 20
        elif 40 <= rsi <= 60:
            confidence_score += 10
        
        # Volatility assessment
        if volatility > price * 0.02:  # 2% volatility
            signals["risk_level"] = "HIGH"
            if confidence_score > 60:
                signals["strength"] = "HIGH"
        elif volatility < price * 0.01:  # 1% volatility
            signals["risk_level"] = "LOW"
            if confidence_score < 40:
                signals["strength"] = "LOW"
        
        # Price momentum
        if abs(price_change) > 5:
            if price_change > 5 and signals["trend"] in ["BULLISH", "STRONG_BULLISH"]:
                signals["entry_points"].append("Strong upward momentum")
                confidence_score += 5
            elif price_change < -5 and signals["trend"] in ["BEARISH", "STRONG_BEARISH"]:
                signals["entry_points"].append("Strong downward momentum")
                confidence_score += 5
        
        signals["confidence"] = min(confidence_score, 100)
        
        # Adjust recommendation based on confidence
        if confidence_score >= 70:
            if "BUY" in signals["recommendation"]:
                signals["recommendation"] = "STRONG_BUY"
            elif "SELL" in signals["recommendation"]:
                signals["recommendation"] = "STRONG_SELL"
        elif confidence_score < 30:
            signals["recommendation"] = "HOLD"
        
        return signals
    
    def suggest_bot_parameters(self, signals: Dict, volatility: float, price: float) -> Dict:
        """Suggest trading bot parameters based on analysis"""
        params = {
            "strategy": "GRID",
            "grid_spacing": "0.5%",
            "take_profit": "1.0%",
            "stop_loss": "2.0%",
            "position_size": "SMALL",
            "timeframe": "15m"
        }
        
        # Adjust based on volatility
        vol_pct = (volatility / price) * 100
        
        if vol_pct > 3:  # High volatility
            params["grid_spacing"] = "1.0%"
            params["take_profit"] = "2.0%"
            params["stop_loss"] = "3.0%"
            params["position_size"] = "VERY_SMALL"
            params["strategy"] = "SCALPING"
        elif vol_pct < 1:  # Low volatility
            params["grid_spacing"] = "0.3%"
            params["take_profit"] = "0.8%"
            params["stop_loss"] = "1.5%"
            params["position_size"] = "MEDIUM"
        
        # Adjust based on trend
        if signals["trend"] == "BULLISH":
            params["bias"] = "LONG"
            params["take_profit"] = str(float(params["take_profit"][:-1]) * 1.2) + "%"
        elif signals["trend"] == "BEARISH":
            params["bias"] = "SHORT"
            params["stop_loss"] = str(float(params["stop_loss"][:-1]) * 0.8) + "%"
        
        # Risk level adjustments
        if signals["risk_level"] == "HIGH":
            params["position_size"] = "VERY_SMALL"
            params["max_open_positions"] = 3
        elif signals["risk_level"] == "LOW":
            params["position_size"] = "MEDIUM"
            params["max_open_positions"] = 8
        else:
            params["max_open_positions"] = 5
        
        return params
    
    def get_market_overview(self) -> Dict:
        """Get overview of top trading pairs"""
        print("Getting market overview...")
        
        overview = {
            "timestamp": datetime.now().isoformat(),
            "top_opportunities": [],
            "market_sentiment": "NEUTRAL",
            "top_gainers": [],
            "top_losers": [],
            "high_volume": []
        }
        
        bullish_count = 0
        bearish_count = 0
        all_analyses = []
        
        for symbol in self.top_pairs:
            try:
                analysis = self.analyze_coin(symbol)
                if "error" not in analysis:
                    all_analyses.append(analysis)
                    
                    overview["top_opportunities"].append({
                        "symbol": symbol,
                        "recommendation": analysis["signals"]["recommendation"],
                        "trend": analysis["signals"]["trend"],
                        "rsi": analysis["rsi"],
                        "price_change_24h": analysis["price_change_24h"],
                        "risk_level": analysis["signals"]["risk_level"],
                        "confidence": analysis["signals"]["confidence"]
                    })
                    
                    if analysis["signals"]["trend"] == "BULLISH":
                        bullish_count += 1
                    elif analysis["signals"]["trend"] == "BEARISH":
                        bearish_count += 1
                
                time.sleep(0.1)  # Rate limiting
            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
        
        # Sort opportunities by confidence
        overview["top_opportunities"].sort(key=lambda x: x["confidence"], reverse=True)
        
        # Get top gainers and losers
        all_analyses.sort(key=lambda x: x["price_change_24h"], reverse=True)
        overview["top_gainers"] = all_analyses[:5]
        overview["top_losers"] = all_analyses[-5:]
        
        # Get high volume coins
        all_analyses.sort(key=lambda x: x["volume_24h"], reverse=True)
        overview["high_volume"] = all_analyses[:5]
        
        # Determine market sentiment
        if bullish_count > bearish_count * 1.5:
            overview["market_sentiment"] = "BULLISH"
        elif bearish_count > bullish_count * 1.5:
            overview["market_sentiment"] = "BEARISH"
        
        return overview
    
    def backtest_strategy(self, symbol: str, strategy: str = "GRID", days: int = 30) -> Dict:
        """Backtest a trading strategy on historical data"""
        print(f"Backtesting {strategy} strategy on {symbol} for {days} days...")
        
        # Get historical data
        kline_response = self.get_kline_data(symbol, "240", days)  # 4-hour candles
        if kline_response["retCode"] != 0:
            return {"error": f"Failed to get historical data for {symbol}"}
        
        klines = kline_response["result"]["list"]
        if len(klines) < 2:
            return {"error": "Insufficient historical data"}
        
        # Simulate trading
        initial_balance = 10000  # $10,000 starting balance
        balance = initial_balance
        positions = []
        trades = []
        
        for i in range(1, len(klines)):
            current_price = float(klines[i][4])
            prev_price = float(klines[i-1][4])
            
            if strategy == "GRID":
                # Simple grid strategy
                grid_levels = [0.98, 0.99, 1.0, 1.01, 1.02]  # 1% grid spacing
                
                for level in grid_levels:
                    if prev_price * level <= current_price < prev_price * (level + 0.01):
                        # Buy signal
                        if balance >= 1000:  # Minimum position size
                            position_size = 1000
                            balance -= position_size
                            positions.append({
                                "entry_price": current_price,
                                "size": position_size,
                                "entry_time": klines[i][0]
                            })
                            trades.append({
                                "type": "BUY",
                                "price": current_price,
                                "size": position_size,
                                "time": klines[i][0]
                            })
                    
                    elif prev_price * (level + 0.01) <= current_price < prev_price * (level + 0.02):
                        # Sell signal
                        if positions:
                            position = positions.pop(0)
                            profit = (current_price - position["entry_price"]) * position["size"] / position["entry_price"]
                            balance += position["size"] + profit
                            trades.append({
                                "type": "SELL",
                                "price": current_price,
                                "size": position["size"],
                                "profit": profit,
                                "time": klines[i][0]
                            })
        
        # Close remaining positions at current price
        final_price = float(klines[-1][4])
        for position in positions:
            profit = (final_price - position["entry_price"]) * position["size"] / position["entry_price"]
            balance += position["size"] + profit
        
        total_return = ((balance - initial_balance) / initial_balance) * 100
        win_trades = len([t for t in trades if t["type"] == "SELL" and t.get("profit", 0) > 0])
        total_trades = len([t for t in trades if t["type"] == "SELL"])
        win_rate = (win_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            "symbol": symbol,
            "strategy": strategy,
            "period_days": days,
            "initial_balance": initial_balance,
            "final_balance": balance,
            "total_return": total_return,
            "total_trades": total_trades,
            "win_rate": win_rate,
            "trades": trades
        }
    
    def generate_portfolio_report(self, positions: List[Dict]) -> Dict:
        """Generate portfolio analysis report"""
        if not positions:
            return {"error": "No positions to analyze"}
        
        total_value = 0
        total_pnl = 0
        sector_allocation = {}
        
        for position in positions:
            symbol = position["symbol"]
            current_value = position["quantity"] * position["current_price"]
            pnl = position.get("unrealized_pnl", 0)
            
            total_value += current_value
            total_pnl += pnl
            
            # Categorize by sector (simplified)
            if "BTC" in symbol or "ETH" in symbol:
                sector = "MAJOR_CRYPTO"
            elif "USDT" in symbol:
                sector = "STABLECOIN"
            else:
                sector = "ALTCOINS"
            
            sector_allocation[sector] = sector_allocation.get(sector, 0) + current_value
        
        # Calculate percentages
        sector_percentages = {k: (v / total_value * 100) for k, v in sector_allocation.items()}
        
        return {
            "total_portfolio_value": total_value,
            "total_unrealized_pnl": total_pnl,
            "portfolio_return": (total_pnl / (total_value - total_pnl) * 100) if (total_value - total_pnl) > 0 else 0,
            "sector_allocation": sector_percentages,
            "position_count": len(positions),
            "risk_score": self.calculate_portfolio_risk(positions)
        }
    
    def calculate_portfolio_risk(self, positions: List[Dict]) -> str:
        """Calculate portfolio risk score"""
        if not positions:
            return "LOW"
        
        # Simple risk calculation based on volatility and concentration
        total_value = sum(p["quantity"] * p["current_price"] for p in positions)
        max_position = max(p["quantity"] * p["current_price"] for p in positions)
        concentration = max_position / total_value
        
        if concentration > 0.5:
            return "VERY_HIGH"
        elif concentration > 0.3:
            return "HIGH"
        elif concentration > 0.2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def suggest_portfolio_rebalancing(self, current_positions: List[Dict], target_allocation: Dict) -> Dict:
        """Suggest portfolio rebalancing actions"""
        suggestions = {
            "actions": [],
            "priority": "MEDIUM",
            "estimated_cost": 0
        }
        
        current_allocation = {}
        total_value = sum(p["quantity"] * p["current_price"] for p in current_positions)
        
        for position in current_positions:
            symbol = position["symbol"]
            current_value = position["quantity"] * position["current_price"]
            current_allocation[symbol] = current_value / total_value * 100
        
        # Compare with target allocation
        for symbol, target_pct in target_allocation.items():
            current_pct = current_allocation.get(symbol, 0)
            diff = target_pct - current_pct
            
            if abs(diff) > 5:  # 5% threshold
                if diff > 0:
                    suggestions["actions"].append({
                        "action": "BUY",
                        "symbol": symbol,
                        "amount": f"${abs(diff) * total_value / 100:.2f}",
                        "reason": f"Underweight by {diff:.1f}%"
                    })
                else:
                    suggestions["actions"].append({
                        "action": "SELL",
                        "symbol": symbol,
                        "amount": f"${abs(diff) * total_value / 100:.2f}",
                        "reason": f"Overweight by {abs(diff):.1f}%"
                    })
        
        # Set priority based on number of actions
        if len(suggestions["actions"]) > 5:
            suggestions["priority"] = "HIGH"
        elif len(suggestions["actions"]) < 2:
            suggestions["priority"] = "LOW"
        
        return suggestions
    
    def monitor_live(self, symbols: List[str], interval: int = 300):
        """Monitor symbols in real-time"""
        print(f"Starting live monitoring for: {', '.join(symbols)}")
        print(f"Update interval: {interval} seconds")
        print("-" * 50)
        
        while True:
            try:
                print(f"\n🕒 Update at {datetime.now().strftime('%H:%M:%S')}")
                print("=" * 60)
                
                for symbol in symbols:
                    analysis = self.analyze_coin(symbol)
                    if "error" not in analysis:
                        self.print_analysis_summary(analysis)
                    
                    time.sleep(1)  # Rate limiting between coins
                
                print(f"\nNext update in {interval} seconds...")
                print("-" * 60)
                time.sleep(interval)
                
            except KeyboardInterrupt:
                print("\nMonitoring stopped by user")
                break
            except Exception as e:
                print(f"Error in monitoring: {e}")
                time.sleep(10)
    
    def print_analysis_summary(self, analysis: Dict):
        """Print formatted analysis summary"""
        print(f"\n📊 {analysis['symbol']}")
        print(f"Price: ${analysis['current_price']:.4f} ({analysis['price_change_24h']:+.2f}%)")
        print(f"RSI: {analysis['rsi']:.1f} | Trend: {analysis['signals']['trend']} | Risk: {analysis['signals']['risk_level']}")
        print(f"Recommendation: {analysis['signals']['recommendation']}")
        
        if analysis['signals']['entry_points']:
            print(f"Signals: {', '.join(analysis['signals']['entry_points'])}")
        
        params = analysis['bot_parameters']
        print(f"Bot Setup: {params['strategy']} | Grid: {params['grid_spacing']} | TP: {params['take_profit']} | SL: {params['stop_loss']}")
    
    def find_best_strategies_now(self, top_n: int = 10) -> Dict:
        """Find the best trading strategies for current market conditions"""
        print(f"🔍 Finding best strategies for current market conditions...")
        print(f"Analyzing top {top_n} opportunities...")
        
        all_analyses = []
        strategy_recommendations = {
            "timestamp": datetime.now().isoformat(),
            "market_conditions": "NEUTRAL",
            "top_strategies": [],
            "strategy_distribution": {},
            "risk_summary": {}
        }
        
        # Analyze all top pairs
        for i, symbol in enumerate(self.top_pairs, 1):
            try:
                print(f"Analyzing {symbol} ({i}/{len(self.top_pairs)})...")
                analysis = self.analyze_coin(symbol)
                
                if "error" not in analysis:
                    # Get strategy recommendation
                    strategy_info = self.analyze_strategy_fit(analysis)
                    analysis["strategy_info"] = strategy_info
                    
                    all_analyses.append(analysis)
                
                time.sleep(0.1)  # Rate limiting
                
            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
        
        # Sort by strategy score
        all_analyses.sort(key=lambda x: x.get("strategy_info", {}).get("score", 0), reverse=True)
        
        # Get top strategies
        strategy_recommendations["top_strategies"] = all_analyses[:top_n]
        
        # Analyze strategy distribution
        strategy_counts = {}
        risk_counts = {"LOW": 0, "MEDIUM": 0, "HIGH": 0}
        
        for analysis in all_analyses:
            strategy = analysis.get("strategy_info", {}).get("recommended_strategy", "UNKNOWN")
            risk = analysis.get("signals", {}).get("risk_level", "MEDIUM")
            
            strategy_counts[strategy] = strategy_counts.get(strategy, 0) + 1
            risk_counts[risk] = risk_counts.get(risk, 0) + 1
        
        strategy_recommendations["strategy_distribution"] = strategy_counts
        strategy_recommendations["risk_summary"] = risk_counts
        
        # Determine overall market conditions
        bullish_count = len([a for a in all_analyses if a.get("signals", {}).get("trend", "").startswith("BULL")])
        bearish_count = len([a for a in all_analyses if a.get("signals", {}).get("trend", "").startswith("BEAR")])
        
        if bullish_count > bearish_count * 1.5:
            strategy_recommendations["market_conditions"] = "BULLISH"
        elif bearish_count > bullish_count * 1.5:
            strategy_recommendations["market_conditions"] = "BEARISH"
        
        return strategy_recommendations
    
    def analyze_strategy_fit(self, analysis: Dict) -> Dict:
        """Analyze which strategy fits best for a given coin"""
        signals = analysis.get("signals", {})
        volatility = analysis.get("volatility", 0)
        current_price = analysis.get("current_price", 1)
        rsi = analysis.get("rsi", 50)
        
        vol_pct = (volatility / current_price) * 100 if current_price > 0 else 0
        
        strategy_scores = {
            "GRID": 0,
            "SCALPING": 0,
            "TREND_FOLLOWING": 0,
            "MEAN_REVERSION": 0,
            "MOMENTUM": 0
        }
        
        # Grid Trading Score
        if vol_pct < 2:  # Low volatility
            strategy_scores["GRID"] += 30
        elif vol_pct < 4:  # Medium volatility
            strategy_scores["GRID"] += 20
        else:
            strategy_scores["GRID"] += 10
        
        if signals.get("trend") == "NEUTRAL":
            strategy_scores["GRID"] += 25
        
        # Scalping Score
        if vol_pct > 3:  # High volatility
            strategy_scores["SCALPING"] += 35
        elif vol_pct > 2:
            strategy_scores["SCALPING"] += 25
        
        if signals.get("strength") == "HIGH":
            strategy_scores["SCALPING"] += 20
        
        # Trend Following Score
        if signals.get("trend") in ["STRONG_BULLISH", "STRONG_BEARISH"]:
            strategy_scores["TREND_FOLLOWING"] += 40
        elif signals.get("trend") in ["BULLISH", "BEARISH"]:
            strategy_scores["TREND_FOLLOWING"] += 25
        
        if signals.get("confidence", 0) > 70:
            strategy_scores["TREND_FOLLOWING"] += 20
        
        # Mean Reversion Score
        if rsi < 25 or rsi > 75:
            strategy_scores["MEAN_REVERSION"] += 35
        elif rsi < 30 or rsi > 70:
            strategy_scores["MEAN_REVERSION"] += 25
        
        if signals.get("trend") == "NEUTRAL":
            strategy_scores["MEAN_REVERSION"] += 15
        
        # Momentum Score
        price_change = analysis.get("price_change_24h", 0)
        if abs(price_change) > 5:
            strategy_scores["MOMENTUM"] += 30
        elif abs(price_change) > 3:
            strategy_scores["MOMENTUM"] += 20
        
        if signals.get("strength") == "HIGH":
            strategy_scores["MOMENTUM"] += 20
        
        # Find best strategy
        best_strategy = max(strategy_scores, key=strategy_scores.get)
        best_score = strategy_scores[best_strategy]
        
        # Calculate strategy-specific parameters
        strategy_params = self.get_strategy_parameters(best_strategy, analysis)
        
        return {
            "recommended_strategy": best_strategy,
            "score": best_score,
            "all_scores": strategy_scores,
            "parameters": strategy_params,
            "reasoning": self.get_strategy_reasoning(best_strategy, analysis)
        }
    
    def get_strategy_parameters(self, strategy: str, analysis: Dict) -> Dict:
        """Get optimal parameters for a specific strategy"""
        signals = analysis.get("signals", {})
        volatility = analysis.get("volatility", 0)
        current_price = analysis.get("current_price", 1)
        
        vol_pct = (volatility / current_price) * 100 if current_price > 0 else 0
        
        if strategy == "GRID":
            if vol_pct < 1.5:
                spacing = "0.3%"
                take_profit = "0.8%"
                stop_loss = "1.5%"
            elif vol_pct < 3:
                spacing = "0.5%"
                take_profit = "1.0%"
                stop_loss = "2.0%"
            else:
                spacing = "1.0%"
                take_profit = "1.5%"
                stop_loss = "2.5%"
            
            return {
                "grid_spacing": spacing,
                "take_profit": take_profit,
                "stop_loss": stop_loss,
                "position_size": "MEDIUM",
                "max_positions": 6,
                "timeframe": "15m"
            }
        
        elif strategy == "SCALPING":
            if vol_pct > 4:
                spacing = "1.5%"
                take_profit = "2.5%"
                stop_loss = "3.5%"
            else:
                spacing = "1.0%"
                take_profit = "2.0%"
                stop_loss = "3.0%"
            
            return {
                "take_profit": take_profit,
                "stop_loss": stop_loss,
                "position_size": "SMALL",
                "max_positions": 3,
                "timeframe": "5m"
            }
        
        elif strategy == "TREND_FOLLOWING":
            trend_strength = "STRONG" if "STRONG" in signals.get("trend", "") else "NORMAL"
            
            if trend_strength == "STRONG":
                take_profit = "3.0%"
                stop_loss = "2.0%"
                position_size = "MEDIUM"
            else:
                take_profit = "2.0%"
                stop_loss = "1.5%"
                position_size = "SMALL"
            
            return {
                "take_profit": take_profit,
                "stop_loss": stop_loss,
                "position_size": position_size,
                "bias": "LONG" if "BULL" in signals.get("trend", "") else "SHORT",
                "timeframe": "30m",
                "max_positions": 4
            }
        
        elif strategy == "MEAN_REVERSION":
            rsi = analysis.get("rsi", 50)
            if rsi < 30 or rsi > 70:
                take_profit = "2.5%"
                stop_loss = "3.0%"
            else:
                take_profit = "2.0%"
                stop_loss = "2.5%"
            
            return {
                "take_profit": take_profit,
                "stop_loss": stop_loss,
                "position_size": "MEDIUM",
                "entry_condition": "RSI extreme",
                "timeframe": "1h",
                "max_positions": 5
            }
        
        else:  # MOMENTUM
            return {
                "take_profit": "2.0%",
                "stop_loss": "1.5%",
                "position_size": "SMALL",
                "timeframe": "15m",
                "max_positions": 4,
                "momentum_threshold": "3%"
            }
    
    def get_strategy_reasoning(self, strategy: str, analysis: Dict) -> str:
        """Get human-readable reasoning for strategy recommendation"""
        signals = analysis.get("signals", {})
        rsi = analysis.get("rsi", 50)
        volatility = analysis.get("volatility", 0)
        current_price = analysis.get("current_price", 1)
        price_change = analysis.get("price_change_24h", 0)
        
        vol_pct = (volatility / current_price) * 100 if current_price > 0 else 0
        
        if strategy == "GRID":
            if vol_pct < 1.5:
                return "Low volatility creates stable price ranges perfect for tight grid trading"
            elif vol_pct < 3:
                return "Medium volatility allows for profitable grid trades with manageable risk"
            else:
                return "Higher volatility requires wider grid spacing but offers larger profit potential"
        
        elif strategy == "SCALPING":
            if vol_pct > 3:
                return "High volatility creates frequent price swings ideal for quick scalping profits"
            else:
                return "Moderate volatility provides scalping opportunities with controlled risk"
        
        elif strategy == "TREND_FOLLOWING":
            trend = signals.get("trend", "")
            if "STRONG" in trend:
                return f"Strong {trend.lower()} trend with high confidence suggests following the momentum"
            else:
                return f"Clear {trend.lower()} trend direction suitable for trend following"
        
        elif strategy == "MEAN_REVERSION":
            if rsi < 25 or rsi > 75:
                return "Extreme RSI levels suggest price will revert to mean, perfect for mean reversion"
            else:
                return "RSI near extreme levels indicates potential reversal opportunities"
        
        else:  # MOMENTUM
            if abs(price_change) > 5:
                return "Strong price momentum suggests continuation, ideal for momentum trading"
            else:
                return "Moderate momentum provides opportunities for momentum-based entries"

def main():
    helper = BybitTradingHelper()
    
    while True:
        print("\n🚀 Bybit Trading Helper")
        print("1. Analyze specific coin")
        print("2. Market overview")
        print("3. Live monitoring")
        print("4. Backtest strategy")
        print("5. Portfolio analysis")
        print("6. Find best strategies now")
        print("7. Exit")
        
        choice = input("\nChoose option (1-7): ").strip()
        
        if choice == "1":
            symbol = input("Enter symbol (e.g., BTCUSDT): ").strip().upper()
            analysis = helper.analyze_coin(symbol)
            
            if "error" in analysis:
                print(f"Error: {analysis['error']}")
            else:
                helper.print_analysis_summary(analysis)
                
                print(f"\n📈 Detailed Analysis:")
                print(f"Volume 24h: ${analysis['volume_24h']:,.0f}")
                print(f"Volatility: {(analysis['volatility']/analysis['current_price']*100):.2f}%")
                print(f"Moving Averages: MA7=${analysis['moving_averages'].get('MA7', 0):.4f}, MA20=${analysis['moving_averages'].get('MA20', 0):.4f}")
                print(f"Confidence Score: {analysis['signals']['confidence']}/100")
                
        elif choice == "2":
            overview = helper.get_market_overview()
            
            print(f"\n📊 Market Overview - {overview['market_sentiment']}")
            print("=" * 60)
            
            print("\n🔥 Top Opportunities (by confidence):")
            for i, opp in enumerate(overview["top_opportunities"][:10], 1):
                print(f"{i:2d}. {opp['symbol']}: {opp['recommendation']} | {opp['trend']} | RSI: {opp['rsi']:.1f} | 24h: {opp['price_change_24h']:+.2f}% | Confidence: {opp['confidence']}/100")
            
            print(f"\n📈 Top Gainers (24h):")
            for gainer in overview["top_gainers"]:
                print(f"   {gainer['symbol']}: +{gainer['price_change_24h']:.2f}% | ${gainer['current_price']:.4f}")
            
            print(f"\n📉 Top Losers (24h):")
            for loser in overview["top_losers"]:
                print(f"   {loser['symbol']}: {loser['price_change_24h']:+.2f}% | ${loser['current_price']:.4f}")
            
            print(f"\n💰 High Volume Coins:")
            for coin in overview["high_volume"]:
                print(f"   {coin['symbol']}: ${coin['volume_24h']:,.0f} | {coin['price_change_24h']:+.2f}%")
        
        elif choice == "3":
            symbols_input = input("Enter symbols to monitor (comma-separated, e.g., BTCUSDT,ETHUSDT): ").strip()
            symbols = [s.strip().upper() for s in symbols_input.split(",") if s.strip()]
            
            if not symbols:
                symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
            
            interval = input("Update interval in seconds (default 300): ").strip()
            interval = int(interval) if interval.isdigit() else 300
            
            helper.monitor_live(symbols, interval)
        
        elif choice == "4":
            symbol = input("Enter symbol to backtest (e.g., BTCUSDT): ").strip().upper()
            strategy = input("Enter strategy (GRID/SCALPING, default GRID): ").strip().upper() or "GRID"
            days = input("Enter number of days to backtest (default 30): ").strip()
            days = int(days) if days.isdigit() else 30
            
            result = helper.backtest_strategy(symbol, strategy, days)
            
            if "error" in result:
                print(f"Error: {result['error']}")
            else:
                print(f"\n📊 Backtest Results for {symbol}")
                print("=" * 50)
                print(f"Strategy: {result['strategy']}")
                print(f"Period: {result['period_days']} days")
                print(f"Initial Balance: ${result['initial_balance']:,.2f}")
                print(f"Final Balance: ${result['final_balance']:,.2f}")
                print(f"Total Return: {result['total_return']:+.2f}%")
                print(f"Total Trades: {result['total_trades']}")
                print(f"Win Rate: {result['win_rate']:.1f}%")
        
        elif choice == "5":
            print("\n📊 Portfolio Analysis")
            print("1. Generate portfolio report")
            print("2. Suggest rebalancing")
            print("3. Back to main menu")
            
            portfolio_choice = input("Choose option (1-3): ").strip()
            
            if portfolio_choice == "1":
                # Example portfolio data
                sample_positions = [
                    {"symbol": "BTCUSDT", "quantity": 0.1, "current_price": 45000, "unrealized_pnl": 500},
                    {"symbol": "ETHUSDT", "quantity": 1.5, "current_price": 2800, "unrealized_pnl": -200},
                    {"symbol": "SOLUSDT", "quantity": 50, "current_price": 95, "unrealized_pnl": 150}
                ]
                
                report = helper.generate_portfolio_report(sample_positions)
                print(f"\n📈 Portfolio Report")
                print("=" * 40)
                print(f"Total Value: ${report['total_portfolio_value']:,.2f}")
                print(f"Unrealized P&L: ${report['total_unrealized_pnl']:,.2f}")
                print(f"Portfolio Return: {report['portfolio_return']:+.2f}%")
                print(f"Position Count: {report['position_count']}")
                print(f"Risk Score: {report['risk_score']}")
                
                print(f"\nSector Allocation:")
                for sector, pct in report['sector_allocation'].items():
                    print(f"  {sector}: {pct:.1f}%")
            
            elif portfolio_choice == "2":
                # Example target allocation
                target_allocation = {
                    "BTCUSDT": 40,
                    "ETHUSDT": 30,
                    "SOLUSDT": 20,
                    "ADAUSDT": 10
                }
                
                sample_positions = [
                    {"symbol": "BTCUSDT", "quantity": 0.1, "current_price": 45000, "unrealized_pnl": 500},
                    {"symbol": "ETHUSDT", "quantity": 1.5, "current_price": 2800, "unrealized_pnl": -200},
                    {"symbol": "SOLUSDT", "quantity": 50, "current_price": 95, "unrealized_pnl": 150}
                ]
                
                suggestions = helper.suggest_portfolio_rebalancing(sample_positions, target_allocation)
                print(f"\n🔄 Rebalancing Suggestions")
                print("=" * 40)
                print(f"Priority: {suggestions['priority']}")
                
                for action in suggestions['actions']:
                    print(f"  {action['action']} {action['symbol']}: {action['amount']} - {action['reason']}")
        
        elif choice == "6":
            print("\n🎯 Find Best Strategies Now")
            print("This will analyze all trading pairs and recommend optimal strategies.")
            
            top_n = input("How many top strategies to show? (default 10): ").strip()
            top_n = int(top_n) if top_n.isdigit() else 10
            
            result = helper.find_best_strategies_now(top_n)
            
            print(f"\n🚀 Best Trading Strategies - {result['market_conditions']} Market")
            print("=" * 70)
            
            print(f"\n📊 Strategy Distribution:")
            for strategy, count in result['strategy_distribution'].items():
                print(f"  {strategy}: {count} pairs")
            
            print(f"\n⚠️  Risk Summary:")
            for risk, count in result['risk_summary'].items():
                print(f"  {risk}: {count} pairs")
            
            print(f"\n🔥 Top {top_n} Strategy Recommendations:")
            for i, analysis in enumerate(result['top_strategies'], 1):
                symbol = analysis['symbol']
                strategy_info = analysis['strategy_info']
                strategy = strategy_info['recommended_strategy']
                score = strategy_info['score']
                reasoning = strategy_info['reasoning']
                params = strategy_info['parameters']
                
                print(f"\n{i:2d}. {symbol} - {strategy} (Score: {score})")
                print(f"    💡 {reasoning}")
                print(f"    ⚙️  Parameters: {params}")
                print(f"    📈 Price: ${analysis['current_price']:.4f} | RSI: {analysis['rsi']:.1f} | Trend: {analysis['signals']['trend']}")
        
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()