# Prediction Tracking & Continuous Improvement System

## Overview

This system automatically stores, validates, and analyzes your stock predictions to continuously improve accuracy. It creates a feedback loop where failed predictions are investigated to identify and fix model weaknesses.

## How It Works

### 1. **Automatic Prediction Storage**
Every prediction is saved with:
- Ticker, timestamp, direction (BULLISH/BEARISH)
- Entry price, targets, stop loss
- Confidence score and reasoning
- Unique ID for tracking

### 2. **Automatic Validation**
The system checks predictions against live market data:
- Pulls current prices from Yahoo Finance
- Compares predicted vs actual direction
- Records if targets or stop-loss were hit
- Calculates return/loss percentage

### 3. **Failure Analysis**
When predictions fail, the system:
- Identifies failure patterns (false bullish vs bearish)
- Analyzes confidence scoring accuracy
- Checks timing issues (same-day vs multi-day failures)
- Correlates failures with specific indicators
- Generates improvement recommendations

### 4. **Performance Metrics**
Tracks over time:
- Prediction accuracy % (overall, bullish, bearish)
- Target hit rate vs stop-loss hit rate
- Average returns on correct vs incorrect predictions
- Confidence score reliability
- Trending performance (improving vs declining)

## Usage

### Recording Predictions

In your `main.py` or `dashboard.py`:

```python
from prediction_tracker import record_prediction, check_previous_predictions

# When making a prediction:
prediction_result = record_prediction(
    ticker='AAPL',
    prediction='BULLISH',
    current_price=150.50,
    target1=155.00,
    target2=160.00,
    stop_loss=148.00,
    confidence=72.5,
    reasoning="Strong uptrend, RSI oversold, MACD bullish crossover"
)
```

### Checking Previous Predictions

```python
# Before making new prediction, check what happened last time:
report = check_previous_predictions('AAPL', days=30)

# Report contains:
# - Previous predictions for this stock
# - Validation results (did they work?)
# - Performance metrics (accuracy, win rate, etc.)
# - Failed predictions analysis
```

### Analyzing Failures

```python
from prediction_tracker import analyze_failed_predictions, print_performance_report

# Get detailed failure analysis:
analysis = analyze_failed_predictions('AAPL')

# Or print formatted report:
print_performance_report('AAPL')
```

## Output Files

### `prediction_history/` Directory

```
prediction_history/
├── predictions.jsonl          # All predictions stored here (one per line)
├── validations.csv            # Validation results with actual vs predicted
├── analysis_report.json       # Latest analysis report
└── performance_metrics.json   # Historical performance metrics
```

### Example `predictions.jsonl` Entry
```json
{
  "id": "AAPL_20260122_143022",
  "ticker": "AAPL",
  "timestamp": "2026-01-22T14:30:22.123456",
  "prediction": "BULLISH",
  "price": 150.50,
  "target1": 155.00,
  "target2": 160.00,
  "stop_loss": 148.00,
  "confidence": 72.5,
  "reasoning": "Strong uptrend, RSI oversold, MACD bullish crossover",
  "saved_at": "2026-01-22T14:30:22.987654"
}
```

### Example Validation Record
```csv
prediction_id,ticker,days_held,predicted_direction,actual_price,price_change_percent,was_correct,confidence
AAPL_20260122_143022,AAPL,2,BULLISH,158.25,5.14,True,72.5
```

## Key Analysis Outputs

### Failure Patterns
```
Failed Bullish Predictions: 8
Failed Bearish Predictions: 3
Average Loss on Failure: -2.35%
Worst Case Loss: -8.75%
```

### Confidence Analysis
```
High Confidence (≥70%) Failures: 4
Medium Confidence (50-70%) Failures: 5
Low Confidence (<50%) Failures: 2
```

### Recommendations Generated
```
1. ⚠️  Many high-confidence predictions failed. 
   Review confidence calculation logic.

2. ⚠️  Bullish predictions failing 3x more than bearish.
   Market trend might be shifting - review trend detection.

3. 💡 Adjust RSI threshold from 70 to 75 for overbought signals.

4. 📉 Accuracy declining from 65% to 52%.
   Retrain model with recent market data.
```

## Continuous Improvement Workflow

### Weekly Cycle

1. **Monday**: Print performance report
   ```python
   print_performance_report('AAPL')
   ```

2. **Analyze Failures**: 
   - Read recommendations
   - Identify patterns
   - Note market conditions

3. **Make Improvements**:
   - Adjust indicator parameters based on recommendations
   - Fix logic in model.py or indicators.py
   - Retrain with recent data

4. **Test Changes**:
   - Make predictions with updated model
   - Compare results to baseline

5. **Document Learning**:
   - Save what worked/didn't
   - Update comments in code
   - Note market conditions

### High-Impact Improvements

The system identifies high-impact improvements:

```python
from prediction_tracker import get_tracker

tracker = get_tracker()
high_impact = tracker.analyzer.identify_high_value_improvements()

# Returns impact of:
# - Filtering low-confidence predictions
# - Tightening stop-loss
# - Avoiding certain market hours
```

## Debugging Failed Predictions

When a prediction fails:

1. **Get the prediction**:
   ```python
   predictions = storage.get_recent_predictions('AAPL', days=1)
   ```

2. **Analyze the context**:
   - What was the reasoning?
   - What was the confidence?
   - What market conditions existed?

3. **Check indicators**:
   - Pull historical data from that day
   - Manually calculate indicators
   - Verify they matched the reasoning

4. **Investigate root cause**:
   - Was indicator calculation wrong?
   - Was logic interpretation wrong?
   - Did market change unexpectedly?
   - Was confidence scoring too optimistic?

5. **Make fix and test**:
   - Implement correction
   - Backtest on historical data
   - Compare before/after accuracy

## Integration with Main System

### In `main.py`:

```python
from prediction_tracker import record_prediction, check_previous_predictions

class StockPredictionSystem:
    def run(self):
        # Before making prediction, check history
        history = check_previous_predictions(self.ticker, days=30)
        if history.get('performance_summary'):
            print(f"Recent Accuracy: {history['performance_summary']['accuracy_percent']}%")
        
        # ... run analysis ...
        
        # After getting prediction, record it
        record_prediction(
            ticker=self.ticker,
            prediction=direction,
            current_price=current_price,
            target1=target1,
            target2=target2,
            stop_loss=stop_loss,
            confidence=confidence_score,
            reasoning=analysis_reasoning
        )
```

### In `dashboard.py`:

```python
import streamlit as st
from prediction_tracker import check_previous_predictions, print_performance_report

# Show prediction history
st.header("Prediction History")
history = check_previous_predictions(ticker, days=30)
st.json(history['performance_summary'])

# Show analysis
st.header("Performance Analysis")
print_performance_report(ticker)
```

## API Reference

### PredictionTracker Methods

```python
from prediction_tracker import PredictionTracker

tracker = PredictionTracker()

# Record a prediction
tracker.record_prediction(ticker, prediction, price, t1, t2, stop, conf, reasoning)

# Check previous predictions
tracker.check_previous_predictions(ticker, days=30)

# Analyze failed predictions
tracker.analyze_failed_predictions(ticker)

# Get improvement suggestions
tracker.get_improvement_suggestions(ticker)

# Generate dashboard
tracker.generate_performance_dashboard(ticker, days=90)

# Print formatted report
tracker.print_performance_report(ticker)
```

### PredictionStorage Methods

```python
from prediction_storage import PredictionStorage

storage = PredictionStorage()

# Save prediction
storage.save_prediction(prediction_dict)

# Get recent predictions
storage.get_recent_predictions(ticker, days=30, limit=10)

# Validate a prediction
storage.validate_prediction(prediction_id)

# Get metrics
storage.get_performance_metrics(ticker, days=90)

# Validate all pending
storage.validate_all_predictions(ticker)
```

### PredictionAnalyzer Methods

```python
from prediction_analyzer import PredictionAnalyzer

analyzer = PredictionAnalyzer()

# Analyze failures
analyzer.analyze_failed_predictions(ticker, days=90)

# Find high-impact improvements
analyzer.identify_high_value_improvements()

# Get improvement roadmap
analyzer.get_improvement_roadmap()

# Save analysis
analyzer.save_analysis(analysis_dict)
```

## Example: Complete Workflow

```python
from prediction_tracker import get_tracker

tracker = get_tracker()

# Step 1: Before trading AAPL, check history
print("\n=== CHECKING HISTORY ===")
history = tracker.check_previous_predictions('AAPL', days=7)
print(f"Last 7 days accuracy: {history['performance_summary']['accuracy_percent']}%")

# Step 2: Analyze what went wrong
print("\n=== ANALYZING FAILURES ===")
analysis = tracker.analyze_failed_predictions('AAPL')
print(f"Failure rate: {analysis['failure_rate_percent']}%")
print("Recommendations:")
for rec in analysis['recommendations']:
    print(f"  - {rec}")

# Step 3: Make new prediction (after improvements applied)
print("\n=== MAKING NEW PREDICTION ===")
tracker.record_prediction(
    ticker='AAPL',
    prediction='BULLISH',
    current_price=150.50,
    target1=155.00,
    target2=160.00,
    stop_loss=148.00,
    confidence=65.0,
    reasoning="Improved RSI threshold, better EMA alignment"
)

# Step 4: Later, validate and get dashboard
print("\n=== PERFORMANCE DASHBOARD ===")
tracker.print_performance_report('AAPL')
```

## Best Practices

1. **Record Everything**: Don't skip recording predictions - the system needs data to learn

2. **Be Honest About Confidence**: Don't inflate confidence scores - they need to be accurate for the system to work

3. **Include Detailed Reasoning**: The reasoning helps identify what went wrong

4. **Review Weekly**: Check recommendations at least weekly

5. **Make One Change at a Time**: When improving, change one thing and measure impact

6. **Backtest Changes**: Before applying improvements, backtest on historical data

7. **Document Learning**: Keep notes on what caused failures and what fixed them

8. **Be Patient**: Need at least 30-50 predictions for meaningful analysis

## Troubleshooting

### "No validation data found"
- Not enough predictions recorded yet
- Need at least 1-2 predictions per ticker
- Wait a few days for validation to trigger

### "Accuracy still low after improvements"
- Market conditions may have changed
- May need more data points
- Consider if indicators are appropriate for current market regime

### "High confidence but low accuracy"
- Confidence calculation is too optimistic
- Need to adjust how confidence is calculated
- Consider external factors (earnings, news, macro events)

### Files not being created
- Check write permissions in directory
- Ensure `prediction_history/` directory is writable
- Check logs for error messages

## Next Steps

1. **Integrate into main.py**: Add prediction recording to your main analysis
2. **Review first predictions**: After 10-20 predictions, check the analysis
3. **Identify first improvement**: Implement highest-impact recommendation
4. **Track improvement**: Compare metrics before and after change
5. **Scale up**: Gradually apply more improvements based on data

---

**Start tracking predictions today to build a self-improving prediction system!**
