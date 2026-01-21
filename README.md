# Stock Market Price Prediction System

## Overview

A professional-grade Python application that predicts stock market price movements using ensemble machine learning, technical analysis, and statistical methods. The system provides comprehensive trading recommendations with risk management.

## Features

### 1. **Multi-Timeframe Analysis**
- Daily, weekly, and monthly data analysis
- 5-10+ years of historical data
- Automatic data validation and cleaning

### 2. **Technical Indicators (Mandatory Set)**
- **Exponential Moving Averages (EMA)**: 20, 50, 200-period
- **RSI (Relative Strength Index)**: Momentum measurement
- **MACD**: Trend and momentum confirmation
- **Bollinger Bands**: Volatility and support/resistance
- **ATR (Average True Range)**: Volatility-adjusted risk calculation
- **Volume Analysis**: Volume MA, OBV, volume spikes
- **Support/Resistance Levels**: Dynamic level identification

### 3. **Prediction Models (Ensemble Approach)**
- **Machine Learning**:
  - Random Forest Classifier
  - Gradient Boosting Classifier
  - Rolling-window validation (no future leakage)
  
- **Statistical Analysis**:
  - EMA crossover systems
  - Momentum scoring
  - Volatility analysis
  
- **Rule-Based Confirmation**:
  - Trend alignment checks
  - Multi-indicator consensus
  - Risk-adjusted scoring

### 4. **Sentiment Analysis**
- Volume strength analysis
- Price action patterns
- Volatility expansion detection
- Trend strength assessment
- Composite sentiment scoring

### 5. **Risk Management**
- **ATR-Based Stop-Loss**: Volatility-adjusted stops (ATR × 1.5)
- **Profit Targets**: Minimum 1:2 reward-to-risk ratio
- **Position Sizing**: Risk-based calculations
- **Support/Resistance Levels**: Dynamic level identification
- **Trailing Stop Logic**: Progressive profit securing

### 6. **Output Format**
```
==============================================================================
TRADING PREDICTION REPORT - AAPL
==============================================================================

Stock: AAPL
Trend: STRONG_UPTREND ↑
Predicted Direction: BULLISH
Entry Price: $150.45
Stop Loss: $148.20
Target 1: $154.95 (R/R: 3.0:1)
Target 2: $159.45 (R/R: 4.5:1)
Confidence Score: 72.5%

Reasoning Summary:
• Trend Analysis: Strong uptrend with price above all key EMAs
• Indicator Alignment: RSI oversold bounce, MACD bullish crossover
• Sentiment: Bullish - Increasing volume, strong price action
• Risk Management: Excellent 3:1 reward-to-risk on first target
```

## Project Structure

```
stock_prediction_system/
├── requirements.txt          # Python dependencies
├── data_loader.py           # Historical data fetching (yfinance)
├── indicators.py            # Technical indicator calculations
├── sentiment.py             # Market sentiment analysis
├── model.py                 # ML and ensemble prediction models
├── risk_management.py       # Stop-loss, targets, position sizing
├── main.py                  # Main orchestrator & CLI
└── README.md                # This file
```

## Installation

### Prerequisites
- Python 3.8+
- pip or conda

### Setup

1. **Clone or navigate to the project directory**:
```bash
cd stock_prediction_system
```

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## Usage

### Command Line Interface

**Basic usage** (analyzes 10 years of data):
```bash
python main.py AAPL
```

**With custom period**:
```bash
python main.py MSFT 5y
```

**Interactive mode** (no arguments):
```bash
python main.py
```
Then enter the stock ticker when prompted.

### Python Script Usage

```python
from main import StockPredictionSystem

# Create prediction system
system = StockPredictionSystem(ticker='AAPL', period='10y')

# Run analysis
results = system.run_analysis(verbose=True)

# Print report
system.print_report()

# Access individual components
current_price = results['current_price']
prediction = results['prediction']
risk_targets = results['risk_targets']
```

## Component Details

### 1. Data Loader (`data_loader.py`)
- Fetches OHLCV data from yfinance
- Creates multi-timeframe data (daily, weekly, monthly)
- Calculates historical volatility
- Identifies price ranges

**Key Methods**:
- `fetch_data()`: Downloads historical data
- `get_multiframe_data()`: Resample to multiple timeframes
- `get_volatility()`: Annualized volatility

### 2. Technical Indicators (`indicators.py`)
- Calculates 11+ technical indicators
- Provides trend, momentum, and volatility analysis
- Analyzes support/resistance levels

**Key Methods**:
- `calculate_all_indicators()`: Compute all indicators
- `analyze_trend()`: Trend direction and strength
- `analyze_momentum()`: RSI and MACD signals
- `analyze_volatility_and_levels()`: Bollinger Bands and ATR

### 3. Sentiment Analysis (`sentiment.py`)
- Analyzes volume strength and spikes
- Examines price action patterns
- Detects volatility expansion
- Rates trend strength
- Generates composite sentiment score

**Key Methods**:
- `analyze_volume_strength()`: Volume metrics
- `analyze_price_action()`: Bullish/bearish pressure
- `analyze_volatility_expansion()`: Volatility changes
- `calculate_composite_sentiment()`: Combined sentiment

### 4. Prediction Model (`model.py`)
- Trains Random Forest and Gradient Boosting models
- Implements rolling-window validation (no leakage)
- Combines ML predictions with technical signals
- Provides confidence scoring

**Key Methods**:
- `prepare_features()`: Feature engineering
- `train_models()`: Train ensemble models
- `predict()`: Make direction predictions
- `_calculate_technical_confidence()`: Technical score

### 5. Risk Management (`risk_management.py`)
- Calculates ATR-based stop-loss
- Determines profit targets (1:2 and higher ratios)
- Analyzes risk-reward profiles
- Identifies support/resistance

**Key Methods**:
- `calculate_stop_loss_and_targets()`: Entry/stop/target levels
- `analyze_risk_reward_profile()`: Trade quality analysis
- `get_support_resistance_levels()`: Dynamic level identification

### 6. Main Orchestrator (`main.py`)
- Coordinates all components
- Provides CLI interface
- Generates formatted reports

## How Predictions Work

### 1. **Data Analysis Phase**
- Load 5-10 years of historical data
- Calculate all technical indicators
- Identify trends and support/resistance

### 2. **Model Training Phase**
- Prepare features from price and volume data
- Train Random Forest classifier (100 trees, max depth 10)
- Train Gradient Boosting classifier (100 estimators)
- Validate using rolling window (no future leakage)

### 3. **Prediction Phase**
- Extract latest features
- Get ML model predictions (probability of up move)
- Calculate technical confidence score
- Combine signals: 60% technical + 40% ML

### 4. **Risk Management Phase**
- Use ATR to set volatility-adjusted stop-loss
- Calculate targets at 2:1 and 3:1 reward-to-risk
- Identify support/resistance levels
- Provide position sizing recommendations

### 5. **Output Phase**
- Generate comprehensive trading report
- Display all reasoning
- Provide confidence metrics
- Include risk management details

## Key Parameters & Thresholds

| Parameter | Value | Reasoning |
|-----------|-------|-----------|
| Lookback Period | 10 years | Captures multiple market cycles |
| EMA Periods | 20, 50, 200 | Golden cross/death cross strategies |
| RSI Period | 14 | Standard momentum measurement |
| MACD | 12, 26, 9 | Default exponential moving average periods |
| Bollinger Bands | 20, 2 std | Standard volatility bands |
| ATR Period | 14 | Volatility measurement period |
| Stop Loss | ATR × 1.5 | Risk-adjusted, prevents whipsaws |
| Min R/R Ratio | 2.0 | Risk management best practice |
| ML Confidence Weight | 40% | Balance ML with technical |
| Technical Weight | 60% | Prioritize proven technical methods |

## Model Architecture

```
Stock Price
    ↓
[Data Loader] → Fetch OHLCV
    ↓
[Technical Indicators] → 11+ Indicators
    ↓
[Feature Engineering] → ML-ready features
    ↓
┌─────────────────────────────────────────┐
│   [Ensemble Prediction]                  │
│   ├─ Random Forest (→ probability)      │
│   └─ Gradient Boosting (→ probability)  │
└─────────────────────────────────────────┘
    ↓
[Signal Combination] → 60% technical + 40% ML
    ↓
[Trend/Momentum Analysis] → Direction + Confidence
    ↓
[Sentiment Analysis] → Volume + Price action
    ↓
[Risk Management] → Stop/Target/Position
    ↓
[Report Generation] → Trading Recommendation
```

## Validation Strategy

- **No Future Leakage**: Models train on past data only
- **Rolling Window**: Test on out-of-sample data
- **Multi-Indicator Confirmation**: Require agreement across methods
- **Risk-Adjusted Targets**: Enforce minimum 1:2 reward-to-risk
- **Volatility Adjustment**: ATR-based stop-loss adapts to market conditions

## Example Output

```
Stock: AAPL
Trend: STRONG_UPTREND
Predicted Move: ↑ BULLISH
Entry Price: $150.45
Stop Loss: $148.20
Target 1: $154.95 (R/R 3.0:1)
Target 2: $159.45 (R/R 4.5:1)
Confidence Score: 72.5%

Reasoning Summary:
- Trend Analysis: Price above EMA20/50/200, strong uptrend
- Indicator Alignment: RSI 48 (strength), MACD bullish
- Sentiment: Increasing volume, strong closes
- Risk Management: Excellent 3:1 reward potential
```

## Important Disclaimers

⚠️ **NOT FINANCIAL ADVICE**
- This system is for educational and research purposes only
- Past performance does not guarantee future results
- Stock market trading carries significant risk
- Always perform your own due diligence
- Consult a qualified financial advisor before trading
- Do not risk more than you can afford to lose

## Limitations & Assumptions

1. **Data Quality**: Assumes yfinance data accuracy
2. **No Real-Time**: Uses daily close data (not intraday)
3. **Past-Based**: Historical patterns may not repeat
4. **No Black Swans**: Cannot predict unprecedented events
5. **Limited APIs**: Uses volume/volatility as sentiment proxy
6. **No Hedging**: Assumes no derivatives or hedges

## Performance Notes

- First run may take 30-60 seconds (model training)
- Subsequent runs ~10-15 seconds
- Requires internet connection (yfinance API calls)
- Optimal results with >1 year of data minimum

## Troubleshooting

**"No data found for ticker"**
- Check ticker spelling (e.g., AAPL not APPLE)
- Verify ticker trades on a US exchange
- Try a longer time period

**"Limited data: only X rows"**
- Ticker may be newly listed
- Try a shorter period (e.g., '5y')
- Still valid but less reliable

**Memory issues**
- Reduce period to '5y' or '3y'
- Close other applications
- Works fine with typical PC specs

## Future Enhancements

- [ ] Real-time streaming data (WebSocket)
- [ ] News sentiment integration (TextBlob/VADER)
- [ ] LSTM deep learning models
- [ ] Options implied volatility analysis
- [ ] Crypto/Forex support
- [ ] Portfolio optimization
- [ ] Backtesting framework
- [ ] Paper trading simulation

## License

Educational and research use only.

## Author

Senior Quantitative Trading Engineer & ML Researcher

---

**Last Updated**: January 2025
