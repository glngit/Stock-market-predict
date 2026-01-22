# INTRADAY TRADING QUICK START GUIDE

## 🚀 Setup (One-Time)

### Windows
```powershell
cd c:\Users\seman\Documents\projects\stock_prediction_system
.\env_stock\Scripts\Activate.ps1
```

### Mac/Linux
```bash
cd ~/Documents/projects/stock_prediction_system
source env_stock/bin/activate
```

## 📊 Run Intraday Analysis

```powershell
# Analyze Apple (1-hour candles, last 5 days) - DEFAULT
python main.py AAPL

# Analyze Microsoft (15-minute candles, last 5 days)
python main.py MSFT 5d 15m

# Analyze Tesla (30-minute candles, 1 month)
python main.py TSLA 1mo 30m

# Analyze Google (5-minute candles, 1 week)
python main.py GOOG 1wk 5m

# Interactive mode
python main.py
# Then enter ticker when prompted

# Supported intervals:
# 1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo
```

## ⏰ Recommended Configurations

### Scalping (Very Short-term)
```powershell
python main.py AAPL 5d 5m      # 5-minute candles
python main.py MSFT 3d 1m      # 1-minute candles (requires premium access)
```

### Day Trading (Short-term)
```powershell
python main.py TSLA 5d 15m     # 15-minute candles
python main.py NFLX 5d 30m     # 30-minute candles
```

### Swing Intraday
```powershell
python main.py AMZN 1mo 1h     # 1-hour candles for intraday momentum
python main.py NVDA 2wk 4h     # 4-hour candles (requires calculation)
```

## 📈 What You Get for Intraday Trading

### Report Output
```
Stock: AAPL
Timeframe: 1h candles (Last 5 days)
Analysis Time: 2024-01-22 14:30:00 EST

═══════════════════════════════════════════════════════════

TREND ANALYSIS
Current Price: $260.73
Trend: SHORT_TERM_UPTREND ↑
Price vs EMA5: ABOVE (+0.25%)
Price vs EMA10: ABOVE (+0.45%)
Price vs EMA20: ABOVE (+1.2%)

═══════════════════════════════════════════════════════════

MOMENTUM ANALYSIS
RSI (9): 65.2 (Neutral zone)
MACD: BULLISH (Signal line cross up)
Volume: HIGH (1.8x average)

═══════════════════════════════════════════════════════════

PREDICTION & SETUP
Predicted Move: BULLISH ↑
Entry Price: $260.73 (Current)
Stop Loss: $259.95 (Tight 1% risk)
Target 1: $262.13 (1.5:1 R/R) ← Take Profit Level 1
Target 2: $263.53 (2.0:1 R/R) ← Take Profit Level 2
Confidence Score: 67.3%

═══════════════════════════════════════════════════════════

INTRADAY NOTES:
• Tight stops suitable for day trading
• Quick profit targets (exit within same trading session)
• Monitor volume for entry confirmation
• Watch for economic events that could spike volatility
• Support levels: $259.50, $258.75
• Resistance levels: $262.50, $264.00
```

## 🎯 Intraday Trading Strategy

### Entry Signals
✅ **BULLISH Setup:**
- Price above EMA 5 & EMA 10
- RSI 30-70 (not extremes)
- MACD bullish (above signal line)
- Volume confirmation (above average)

✅ **BEARISH Setup:**
- Price below EMA 5 & EMA 10
- RSI showing overbought signals
- MACD bearish (below signal line)
- Volume confirming selling pressure

### Exit Rules
1. **Take Profit at Target 1** (1.5:1 R/R) - Close 50% position
2. **Move Stop to Breakeven** - Risk management
3. **Trail Profit 2** (2.0:1 R/R) - Let winner run
4. **Hard Stop at Stop Loss** - Always honor the stop

### Time Management
- **Morning Session** (9:30-11:00 EST): High volatility, wide spreads
- **Mid-Day** (11:00-14:00 EST): Lower volatility, tighter ranges
- **Close** (14:00-16:00 EST): Increasing volatility, big moves
- **Avoid**: First 15 min (gap handling), Last 15 min (close rush)

## 📊 Key Differences: Intraday vs Swing Trading

| Feature | Intraday | Swing (Original) |
|---------|----------|-----------------|
| **Data** | 1h/15m candles | Daily candles |
| **Period** | 5d-1mo | 5y-10y |
| **EMA Periods** | 5, 10, 20 | 20, 50, 200 |
| **RSI Period** | 9 (faster) | 14 (standard) |
| **MACD** | 5,13,5 (faster) | 12,26,9 (standard) |
| **Stop Loss** | 1% (tight) | 2% (wider) |
| **Targets** | 1.5:1, 2.0:1 | 2:1, 3:1 |
| **Exit** | Same day | Multiple days |

## ⚠️ Intraday Trading Risks

1. **Gap Risk**: Overnight gaps can hit stops
2. **Slippage**: Actual fills may be worse than predicted
3. **Commissions**: More trades = higher costs
4. **Emotional Trading**: Quick moves test discipline
5. **News Risk**: Economic events cause sudden moves

## 💡 Best Practices

✅ **DO**:
- Use tight stops to limit losses
- Take profits at predefined targets
- Trade liquid stocks (high volume)
- Keep a trading journal
- Follow the system signals
- Manage risk first, profits second

❌ **DON'T**:
- Chase falling prices
- Average down on losers
- Ignore stop losses
- Trade illiquid stocks
- Trade too many positions
- Revenge trade after losses

## 🔧 System Components for Intraday

| Component | Intraday Optimization |
|-----------|----------------------|
| **Data** | 1h candles, 5-day lookback |
| **EMA** | Shorter periods (5,10,20) |
| **RSI** | 9-period (faster reaction) |
| **MACD** | 5,13,5 settings |
| **ATR** | 9-period (tighter stops) |
| **Support/Resistance** | Intraday levels |

## 📞 Usage Examples

```powershell
# Apple intraday (1h candles)
python main.py AAPL

# Microsoft 15-min scalp setup
python main.py MSFT 5d 15m

# Tesla 30-min swing
python main.py TSLA 1mo 30m

# Google 1-week hourly analysis
python main.py GOOG 1wk 1h

# Netflix weekly view
python main.py NFLX 2wk 1h
```

## 🎯 Expected Output Time
- First run: 20-30 seconds
- Subsequent: 5-10 seconds

## 📈 Performance Tips

1. **Start small** - Test on small positions first
2. **Paper trade** - Practice without real money
3. **Keep stats** - Track win rate & average R/R
4. **Stay disciplined** - Follow signals, not emotions
5. **Optimize timing** - Trade most active hours

## ✅ Ready to Trade Intraday?

```powershell
python main.py AAPL
```

**Remember**: Past performance is not indicative of future results. 
Trade responsibly and use proper risk management!

---

**Need swing trading?** Use original version with daily candles
**Questions?** Check README.md for full documentation
