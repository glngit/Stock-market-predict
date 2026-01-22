# Implementation Guide - Adding Prediction Tracking to Your System

This guide walks you through integrating the prediction tracking system into your existing code step-by-step.

---

## Step 1: Verify Installation

```powershell
cd stock_prediction_system
python setup_prediction_tracking.py
```

This will:
- ✅ Check all dependencies
- ✅ Create prediction_history/ directory
- ✅ Test the system
- ✅ Show usage examples

---

## Step 2: Integrate into main.py

### Current main.py Structure
```python
class StockPredictionSystem:
    def run(self):
        # 1. Load data
        # 2. Calculate indicators
        # 3. Make prediction
        # 4. Output results
```

### Updated main.py with Tracking

Replace your current `main.py` section that outputs predictions with this:

```python
"""
Main Application Module with Prediction Tracking
"""

import sys
import logging
from datetime import datetime
from typing import Optional

from data_loader import StockDataLoader
from indicators import TechnicalIndicators
from sentiment import SentimentAnalyzer
from model import PredictionModel
from risk_management import RiskManager
from prediction_tracker import record_prediction, check_previous_predictions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class StockPredictionSystem:
    """Main orchestrator with prediction tracking."""
    
    def __init__(self, ticker: str, period: str = '5y'):
        self.ticker = ticker.upper()
        self.period = period
        self.results = {}
    
    def check_previous_performance(self):
        """Check and display previous prediction performance."""
        print("\n" + "="*70)
        print(f"📋 CHECKING PREVIOUS PREDICTIONS FOR {self.ticker}")
        print("="*70)
        
        history = check_previous_predictions(self.ticker, days=30)
        
        if not history.get('performance_summary'):
            print("ℹ️  No previous predictions found for this stock.")
            return
        
        metrics = history['performance_summary']
        
        print(f"\n📊 Performance (Last 30 days):")
        print(f"   • Total Predictions: {metrics.get('total_predictions', 0)}")
        print(f"   • Accuracy: {metrics.get('accuracy_percent', 0)}%")
        print(f"   • Bullish Accuracy: {metrics.get('bullish_accuracy', 0)}%")
        print(f"   • Bearish Accuracy: {metrics.get('bearish_accuracy', 0)}%")
        print(f"   • Target Hit Rate: {metrics.get('target_hit_rate', 0)}%")
        print(f"   • Avg Return: {metrics.get('avg_return_percent', 0)}%")
        
        # Show last few predictions
        if history.get('previous_predictions'):
            print(f"\n📈 Last 3 Predictions:")
            for i, pred in enumerate(history['previous_predictions'][:3], 1):
                print(f"   {i}. {pred['timestamp'][:10]} - {pred['prediction']:7} "
                      f"@ ${pred['price']:.2f} (Confidence: {pred['confidence']}%)")
    
    def run(self):
        """Run prediction with tracking."""
        
        # STEP 1: Check previous performance
        self.check_previous_performance()
        
        # STEP 2: Run your normal analysis
        print("\n" + "="*70)
        print(f"🔍 ANALYZING {self.ticker}")
        print("="*70)
        
        try:
            loader = StockDataLoader(self.ticker)
            df = loader.fetch_data(self.period)
            
            logger.info(f"Loaded {len(df)} candles for {self.ticker}")
            
            indicators = TechnicalIndicators(df)
            tech_indicators = indicators.calculate_all()
            
            sentiment = SentimentAnalyzer(self.ticker)
            sentiment_data = sentiment.analyze()
            
            model = PredictionModel(df, tech_indicators)
            direction, confidence = model.predict()
            
            risk_manager = RiskManager(df, direction)
            targets, stop_loss = risk_manager.calculate_risk_management()
            
            current_price = df['Close'].iloc[-1]
            
            # Display results
            self.display_results(
                direction, confidence, current_price, targets, stop_loss,
                tech_indicators, sentiment_data
            )
            
            # STEP 3: Record the prediction
            print("\n💾 Recording prediction...")
            
            reasoning = self._build_reasoning(tech_indicators, sentiment_data, df)
            
            prediction_record = record_prediction(
                ticker=self.ticker,
                prediction=direction,
                current_price=current_price,
                target1=targets['target1'],
                target2=targets['target2'],
                stop_loss=stop_loss,
                confidence=confidence,
                reasoning=reasoning
            )
            
            print(f"✅ Prediction saved with ID: {prediction_record['id']}")
            self.results = prediction_record
            
        except Exception as e:
            logger.error(f"Error: {e}")
            raise
    
    def _build_reasoning(self, tech_indicators, sentiment_data, df):
        """Build detailed reasoning for the prediction."""
        rsi = tech_indicators['RSI'][-1]
        macd = tech_indicators['MACD'][-1]
        macd_signal = tech_indicators['MACD_signal'][-1]
        
        reasons = []
        
        # RSI analysis
        if rsi > 70:
            reasons.append(f"RSI overbought ({rsi:.1f})")
        elif rsi < 30:
            reasons.append(f"RSI oversold ({rsi:.1f})")
        else:
            reasons.append(f"RSI neutral ({rsi:.1f})")
        
        # MACD analysis
        if macd > macd_signal:
            reasons.append("MACD bullish crossover")
        else:
            reasons.append("MACD bearish crossover")
        
        # Trend analysis
        close = df['Close'].iloc[-1]
        ema20 = tech_indicators['EMA_20'][-1]
        ema50 = tech_indicators['EMA_50'][-1]
        
        if close > ema20 > ema50:
            reasons.append("Strong uptrend (price > EMA20 > EMA50)")
        elif close < ema20 < ema50:
            reasons.append("Strong downtrend (price < EMA20 < EMA50)")
        else:
            reasons.append("Mixed trend signals")
        
        return "; ".join(reasons)
    
    def display_results(self, direction, confidence, price, targets, 
                       stop_loss, indicators, sentiment):
        """Display prediction results."""
        
        print(f"\n{'='*70}")
        print(f"Stock: {self.ticker}")
        print(f"Price: ${price:.2f}")
        print(f"{'='*70}\n")
        
        print(f"🎯 PREDICTION: {direction}")
        print(f"📊 Confidence: {confidence:.1f}%\n")
        
        print("📈 Targets:")
        print(f"   Target 1: ${targets['target1']:.2f} (Risk/Reward: {targets['reward_1']:.1f}:1)")
        print(f"   Target 2: ${targets['target2']:.2f} (Risk/Reward: {targets['reward_2']:.1f}:1)")
        print(f"🛑 Stop Loss: ${stop_loss:.2f}\n")
        
        print("🔍 Indicators:")
        print(f"   RSI(14): {indicators['RSI'][-1]:.1f}")
        print(f"   MACD: {indicators['MACD'][-1]:.4f}")
        print(f"   Bollinger: {indicators['BB_upper'][-1]:.2f} - {indicators['BB_lower'][-1]:.2f}")


def main():
    """Main entry point."""
    
    ticker = input("Enter stock ticker (default: AAPL): ").strip().upper() or "AAPL"
    period = input("Enter period (default: 5y): ").strip() or "5y"
    
    system = StockPredictionSystem(ticker, period)
    system.run()


if __name__ == "__main__":
    main()
```

---

## Step 3: Integrate into dashboard.py

Add this section to your Streamlit dashboard:

```python
import streamlit as st
from prediction_tracker import (
    record_prediction, 
    check_previous_predictions,
    analyze_failed_predictions,
    print_performance_report
)

# ============= SECTION 1: Performance Overview =============
st.header("📊 Prediction Performance")

ticker = st.sidebar.text_input("Ticker:", "AAPL").upper()
days = st.sidebar.slider("Days to analyze:", 7, 90, 30)

# Get history
history = check_previous_predictions(ticker, days=days)

if history.get('performance_summary'):
    metrics = history['performance_summary']
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Accuracy", f"{metrics['accuracy_percent']}%")
    with col2:
        st.metric("Bullish", f"{metrics['bullish_accuracy']}%")
    with col3:
        st.metric("Bearish", f"{metrics['bearish_accuracy']}%")
    with col4:
        st.metric("Target Rate", f"{metrics['target_hit_rate']}%")
    
    # Detailed metrics table
    st.subheader("Detailed Metrics")
    st.dataframe({
        'Metric': [
            'Total Predictions',
            'Correct',
            'Avg Return %',
            'Max Gain %',
            'Max Loss %',
            'Avg Confidence'
        ],
        'Value': [
            metrics['total_predictions'],
            metrics['correct_predictions'],
            f"{metrics['avg_return_percent']:.2f}%",
            f"{metrics['max_gain_percent']:.2f}%",
            f"{metrics['max_loss_percent']:.2f}%",
            f"{metrics['avg_confidence']:.1f}"
        ]
    })

# ============= SECTION 2: Make Prediction =============
st.header("🎯 Make New Prediction")

col1, col2, col3 = st.columns(3)
with col1:
    current_price = st.number_input("Entry Price:", value=100.0)
with col2:
    target1 = st.number_input("Target 1:", value=110.0)
with col3:
    target2 = st.number_input("Target 2:", value=120.0)

col1, col2, col3 = st.columns(3)
with col1:
    stop_loss = st.number_input("Stop Loss:", value=95.0)
with col2:
    direction = st.selectbox("Direction:", ["BULLISH", "BEARISH"])
with col3:
    confidence = st.slider("Confidence:", 0, 100, 65)

reasoning = st.text_area("Reasoning:", 
    placeholder="Technical setup, indicators, market conditions...")

if st.button("💾 Record Prediction", use_container_width=True):
    prediction = record_prediction(
        ticker=ticker,
        prediction=direction,
        current_price=current_price,
        target1=target1,
        target2=target2,
        stop_loss=stop_loss,
        confidence=confidence,
        reasoning=reasoning
    )
    st.success(f"✅ Prediction recorded! ID: {prediction['id']}")

# ============= SECTION 3: Analysis & Recommendations =============
st.header("💡 Analysis & Recommendations")

analysis = analyze_failed_predictions(ticker)

if analysis and 'recommendations' in analysis:
    for i, rec in enumerate(analysis['recommendations'], 1):
        with st.expander(f"Recommendation {i}"):
            st.write(rec)

# ============= SECTION 4: Recent Predictions =============
if history.get('previous_predictions'):
    st.header("📈 Recent Predictions")
    
    predictions_list = []
    for pred in history['previous_predictions'][:10]:
        predictions_list.append({
            'Date': pred['timestamp'][:10],
            'Direction': pred['prediction'],
            'Price': f"${pred['price']:.2f}",
            'T1': f"${pred['target1']:.2f}",
            'T2': f"${pred['target2']:.2f}",
            'Stop': f"${pred['stop_loss']:.2f}",
            'Conf': f"{pred['confidence']}%"
        })
    
    st.dataframe(predictions_list, use_container_width=True)
```

---

## Step 4: Create Daily Monitoring Script

Create `check_predictions.py`:

```python
#!/usr/bin/env python3
"""
Daily Prediction Monitoring Script
Run this each day to check your predictions.
"""

from prediction_tracker import print_performance_report, check_previous_predictions
import sys

def main():
    """Check all tracked tickers."""
    
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'TSLA']  # Add your tickers
    
    print("\n" + "🚀" * 40)
    print("DAILY PREDICTION CHECK")
    print("🚀" * 40)
    
    for ticker in tickers:
        try:
            print_performance_report(ticker)
        except Exception as e:
            print(f"Error checking {ticker}: {e}")
    
    print("\n✅ Check complete!")

if __name__ == "__main__":
    main()
```

Run daily with:
```powershell
python check_predictions.py
```

---

## Step 5: Create Weekly Improvement Report

Create `weekly_report.py`:

```python
#!/usr/bin/env python3
"""
Weekly Improvement Report
Generate actionable improvements every week.
"""

from prediction_tracker import get_tracker
from datetime import datetime
import json

def generate_weekly_report(output_file=None):
    """Generate weekly improvement report."""
    
    tracker = get_tracker()
    
    report = {
        'week': datetime.now().strftime('%Y-W%U'),
        'generated': datetime.now().isoformat(),
        'tickers': {}
    }
    
    # Analyze each ticker
    for ticker in ['AAPL', 'MSFT', 'GOOGL']:
        analysis = tracker.analyze_failed_predictions(ticker)
        metrics = tracker.storage.get_performance_metrics(ticker, days=7)
        
        report['tickers'][ticker] = {
            'metrics': metrics,
            'failure_patterns': analysis.get('failure_patterns', {}),
            'recommendations': analysis.get('recommendations', []),
        }
    
    # Save report
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
    
    # Print report
    print("\n" + "="*70)
    print("WEEKLY IMPROVEMENT REPORT")
    print("="*70)
    print(f"\nWeek: {report['week']}\n")
    
    for ticker, data in report['tickers'].items():
        print(f"\n{ticker}:")
        print(f"  Accuracy: {data['metrics'].get('accuracy_percent', 0)}%")
        print(f"  Top Recommendation:")
        if data['recommendations']:
            print(f"    {data['recommendations'][0]}")
    
    return report

if __name__ == "__main__":
    generate_weekly_report('weekly_report.json')
```

Run weekly:
```powershell
python weekly_report.py
```

---

## Step 6: Test Everything

### Test 1: Record a Test Prediction
```python
from prediction_tracker import record_prediction

record_prediction(
    ticker='TEST',
    prediction='BULLISH',
    current_price=100.0,
    target1=105.0,
    target2=110.0,
    stop_loss=95.0,
    confidence=65.0,
    reasoning="Test prediction"
)
```

### Test 2: Check History
```python
from prediction_tracker import check_previous_predictions

history = check_previous_predictions('TEST')
print(f"Found {history['total_predictions']} prediction(s)")
```

### Test 3: Print Report
```python
from prediction_tracker import print_performance_report

print_performance_report('TEST')
```

---

## Step 7: Automate (Optional)

Create `scheduler.py`:

```python
"""
Automated Prediction Tracking Scheduler
"""

import schedule
import time
from datetime import datetime
from prediction_tracker import get_tracker

def daily_validation():
    """Run daily validation of pending predictions."""
    print(f"\n[{datetime.now()}] Running daily validation...")
    
    tracker = get_tracker()
    for ticker in ['AAPL', 'MSFT', 'GOOGL']:
        tracker.storage.validate_all_predictions(ticker)
    
    print("✅ Validation complete")

def weekly_analysis():
    """Run weekly analysis."""
    print(f"\n[{datetime.now()}] Running weekly analysis...")
    
    from weekly_report import generate_weekly_report
    generate_weekly_report()
    
    print("✅ Analysis complete")

if __name__ == "__main__":
    # Schedule tasks
    schedule.every().day.at("16:30").do(daily_validation)  # 4:30 PM
    schedule.every().sunday.at("18:00").do(weekly_analysis)  # Sunday 6 PM
    
    print("📅 Scheduler started. Running tasks...")
    
    while True:
        schedule.run_pending()
        time.sleep(60)
```

Run with:
```powershell
python scheduler.py
```

---

## Complete Integration Checklist

- [ ] Run `python setup_prediction_tracking.py`
- [ ] Read `PREDICTION_TRACKING_GUIDE.md`
- [ ] Update `main.py` with tracking code
- [ ] Update `dashboard.py` with tracking sections
- [ ] Create `check_predictions.py`
- [ ] Create `weekly_report.py`
- [ ] Test by recording a prediction
- [ ] Make 10-20 predictions
- [ ] Run performance report
- [ ] Implement first improvement
- [ ] Compare before/after metrics
- [ ] Set up automatic monitoring (optional)

---

## Next: Make Predictions & Improve

1. **Week 1**: Record baseline predictions
   ```python
   for day in range(7):
       make_prediction()  # Records automatically
   ```

2. **Week 2**: Analyze results
   ```python
   print_performance_report('AAPL')
   # See: accuracy %, failure patterns, recommendations
   ```

3. **Week 3**: Implement improvements
   ```python
   # Edit: model.py, indicators.py
   # Update: parameter values based on recommendations
   # Test: on new predictions
   ```

4. **Week 4**: Measure impact
   ```python
   # Compare: old model vs new model accuracy
   # Document: what worked
   # Repeat: back to step 2
   ```

---

## Help & Documentation

- **Full Guide**: `PREDICTION_TRACKING_GUIDE.md`
- **Examples**: `prediction_tracking_examples.py`
- **API Docs**: Docstrings in `prediction_tracker.py`
- **Setup Help**: `python setup_prediction_tracking.py`

---

**You're ready to build a self-improving prediction system!**
