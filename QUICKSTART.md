# QUICK START GUIDE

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

## 📊 Run Analysis

### Option 1: Command Line Analysis
```powershell
# Analyze Apple (10 years)
python main.py AAPL

# Analyze Microsoft (5 years)
python main.py MSFT 5y

# Analyze Tesla (1 year)
python main.py TSLA 1y

# Interactive mode
python main.py
# Then enter ticker when prompted
```

### Option 2: Dashboard UI (Recommended)
```powershell
streamlit run dashboard.py
```
**This will open an interactive web interface in your browser where you can:**
- Enter stock tickers
- View real-time charts and analysis
- Compare multiple stocks
- Export reports
- See predictions with confidence scores

## 📈 What You Get

### Report Output
```
Stock: AAPL
Trend: STRONG_UPTREND ↑
Predicted Move: BEARISH ↓
Entry Price: $260.73
Stop Loss: $266.56
Target 1: $249.07 (Risk/Reward: 2.0:1)
Target 2: $243.24 (Risk/Reward: 3.0:1)
Confidence Score: 41.5%

Reasoning:
• Trend: Price below EMAs
• Momentum: OVERSOLD RSI, BEARISH MACD
• Sentiment: NEUTRAL (mixed signals)
• Risk/Reward: GOOD setup with 2:1 ratio
```

## 📁 Key Files

- **main.py** - Run this to start analysis
- **README.md** - Full documentation
- **PROJECT_SUMMARY.md** - Detailed project info
- **requirements.txt** - All dependencies

## 🔍 How It Works

1. **Downloads** → 5-10 years of stock data
2. **Analyzes** → Calculates 11+ technical indicators
3. **Evaluates** → Runs 2 ML models (Random Forest + Gradient Boosting)
4. **Predicts** → Direction + Confidence score
5. **Calculates** → Stop-loss + Profit targets (2:1 reward-risk)
6. **Reports** → Comprehensive trading analysis

## 💡 System Components

| Component | Function |
|-----------|----------|
| **data_loader.py** | Fetch historical data |
| **indicators.py** | Calculate technical indicators |
| **sentiment.py** | Analyze market sentiment |
| **model.py** | ML prediction models |
| **risk_management.py** | Stop-loss & profit targets |
| **main.py** | Run complete analysis |

## 🎯 Indicators Used

- **Trend**: EMA(20, 50, 200)
- **Momentum**: RSI(14), MACD(12,26,9)
- **Volatility**: ATR(14), Bollinger Bands
- **Volume**: Volume MA, OBV
- **Support/Resistance**: Dynamic levels

## ⚠️ Important

**This is for education & research only**
- Not financial advice
- Consult a financial advisor
- Do your own due diligence
- Trading carries significant risk

## 🆘 Troubleshooting

**"No data found"**
- Check ticker spelling (AAPL not APPLE)
- Verify US exchange listing

**"ModuleNotFoundError"**
- Activate environment: `.\env_stock\Scripts\Activate.ps1`

**"Limited data"**
- Stock may be newly listed
- Try shorter period: `python main.py TICKER 3y`

## 📞 Usage Examples

```powershell
# Standard analysis
python main.py GOOG

# Specific period
python main.py AMZN 5y
python main.py NFLX 2y
python main.py NVDA 1y

# Latest data (quick check)
python main.py AMD 3y
```

## ✅ Expected Output Time
- First run: 30-45 seconds (model training)
- Subsequent: 10-15 seconds

## 🎓 Next Steps

1. **Test** different stocks
2. **Review** the README.md for details
3. **Check** PROJECT_SUMMARY.md for architecture
4. **Explore** the Python files to understand the code
5. **Customize** parameters (risk %, indicators, etc.)

---

**Ready to analyze stocks? Run:**
```powershell
python main.py AAPL
```
