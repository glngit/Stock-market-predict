"""
Example: Integration of Prediction Tracking into your existing system
This shows how to use the prediction tracking system with your current code.
"""

# ============================================================================
# EXAMPLE 1: Simple Integration in main.py
# ============================================================================

def example_main_integration():
    """
    How to integrate prediction tracking in your main.py
    """
    from prediction_tracker import record_prediction, check_previous_predictions
    from data_loader import StockDataLoader
    from indicators import TechnicalIndicators
    from model import PredictionModel
    
    ticker = 'AAPL'
    
    # STEP 1: Check previous predictions before making new one
    print("\n📋 CHECKING PREVIOUS PREDICTIONS...")
    history = check_previous_predictions(ticker, days=30)
    
    if history.get('performance_summary'):
        metrics = history['performance_summary']
        print(f"✅ Accuracy on {ticker}: {metrics.get('accuracy_percent', 0)}%")
        print(f"📊 Bullish Accuracy: {metrics.get('bullish_accuracy', 0)}%")
        print(f"📊 Bearish Accuracy: {metrics.get('bearish_accuracy', 0)}%")
        
        # OPTIONAL: Skip prediction if accuracy is too low
        if metrics.get('accuracy_percent', 0) < 40:
            print("⚠️  Recent accuracy too low. Skipping prediction until model improves.")
            return
    
    # STEP 2: Run your normal analysis
    print("\n🔍 RUNNING ANALYSIS...")
    loader = StockDataLoader(ticker)
    df = loader.fetch_data('5y')
    
    indicators = TechnicalIndicators(df)
    tech_indicators = indicators.calculate_all()
    
    model = PredictionModel(df, tech_indicators)
    direction, confidence = model.predict()
    
    # ... (rest of your analysis) ...
    current_price = df['Close'].iloc[-1]
    targets, stop_loss = calculate_targets_and_stops(df, direction)
    
    # STEP 3: Record the prediction
    print("\n💾 RECORDING PREDICTION...")
    prediction_record = record_prediction(
        ticker=ticker,
        prediction=direction,
        current_price=current_price,
        target1=targets['target1'],
        target2=targets['target2'],
        stop_loss=stop_loss,
        confidence=confidence,
        reasoning=f"Direction: {direction}, RSI: {tech_indicators['RSI'][-1]:.1f}, "
                  f"MACD: {'Bullish' if tech_indicators['MACD'][-1] > 0 else 'Bearish'}"
    )
    
    print(f"✅ Prediction recorded with ID: {prediction_record['id']}")
    return prediction_record


# ============================================================================
# EXAMPLE 2: Dashboard Integration (Streamlit)
# ============================================================================

def example_dashboard_integration():
    """
    How to show prediction tracking in your Streamlit dashboard
    """
    import streamlit as st
    from prediction_tracker import get_tracker, check_previous_predictions
    
    st.set_page_config(page_title="Stock Prediction Dashboard", layout="wide")
    
    # Sidebar for ticker selection
    ticker = st.sidebar.text_input("Enter Stock Ticker:", "AAPL").upper()
    days = st.sidebar.slider("Days to analyze:", 7, 90, 30)
    
    # ===== SECTION 1: Current Prediction =====
    st.header(f"📈 {ticker} - Make Prediction")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Current Price", "$150.50")
    with col2:
        st.metric("Technical Signal", "BULLISH ✅")
    with col3:
        st.metric("Confidence", "72.5%")
    
    # Make prediction button
    if st.button("🎯 Record This Prediction"):
        from prediction_tracker import record_prediction
        record_prediction(
            ticker=ticker,
            prediction="BULLISH",
            current_price=150.50,
            target1=155.00,
            target2=160.00,
            stop_loss=148.00,
            confidence=72.5,
            reasoning="Technical analysis shows bullish signals"
        )
        st.success("✅ Prediction recorded!")
    
    st.divider()
    
    # ===== SECTION 2: Prediction History =====
    st.header(f"📊 {ticker} - Prediction History ({days} days)")
    
    history = check_previous_predictions(ticker, days=days)
    
    if history.get('performance_summary'):
        metrics = history['performance_summary']
        
        # Show metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            accuracy = metrics.get('accuracy_percent', 0)
            st.metric(
                "Overall Accuracy",
                f"{accuracy}%",
                delta="↑" if accuracy > 50 else "↓"
            )
        
        with col2:
            bullish_acc = metrics.get('bullish_accuracy', 0)
            st.metric("Bullish Accuracy", f"{bullish_acc}%")
        
        with col3:
            bearish_acc = metrics.get('bearish_accuracy', 0)
            st.metric("Bearish Accuracy", f"{bearish_acc}%")
        
        with col4:
            target_hit = metrics.get('target_hit_rate', 0)
            st.metric("Target Hit Rate", f"{target_hit}%")
        
        # Detailed metrics table
        st.subheader("Detailed Metrics")
        metrics_df = {
            'Total Predictions': metrics.get('total_predictions', 0),
            'Correct Predictions': metrics.get('correct_predictions', 0),
            'Avg Return %': metrics.get('avg_return_percent', 0),
            'Max Gain %': metrics.get('max_gain_percent', 0),
            'Max Loss %': metrics.get('max_loss_percent', 0),
            'Avg Confidence': metrics.get('avg_confidence', 0),
        }
        st.dataframe(metrics_df, use_container_width=True)
    
    st.divider()
    
    # ===== SECTION 3: Recent Predictions Table =====
    if history.get('previous_predictions'):
        st.subheader("Recent Predictions")
        
        predictions_df = []
        for pred in history['previous_predictions'][:10]:  # Last 10
            predictions_df.append({
                'Date': pred['timestamp'][:10],
                'Direction': pred['prediction'],
                'Confidence': f"{pred['confidence']}%",
                'Price': f"${pred['price']:.2f}",
                'Target 1': f"${pred['target1']:.2f}",
                'Target 2': f"${pred['target2']:.2f}",
                'Stop Loss': f"${pred['stop_loss']:.2f}",
            })
        
        st.dataframe(predictions_df, use_container_width=True)
    
    st.divider()
    
    # ===== SECTION 4: Analysis & Recommendations =====
    st.header("🔍 Analysis & Recommendations")
    
    from prediction_tracker import analyze_failed_predictions
    analysis = analyze_failed_predictions(ticker)
    
    if analysis and 'recommendations' in analysis:
        st.subheader("📋 Recommendations to Improve Model")
        
        for i, rec in enumerate(analysis['recommendations'], 1):
            with st.expander(f"Recommendation {i}", expanded=i==1):
                st.write(rec)
    
    if analysis and 'failure_patterns' in analysis:
        st.subheader("❌ Failure Patterns")
        
        patterns = analysis['failure_patterns']
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric(
                "Failed Bullish Predictions",
                patterns.get('false_bullish', 0)
            )
            st.metric(
                "Failed Bearish Predictions",
                patterns.get('false_bearish', 0)
            )
        
        with col2:
            st.metric(
                "Avg Loss on Failure",
                f"{patterns.get('avg_loss_on_failure', 0):.2f}%"
            )
            st.metric(
                "Worst Case Loss",
                f"{patterns.get('worst_case_loss', 0):.2f}%"
            )


# ============================================================================
# EXAMPLE 3: Automated Daily Report
# ============================================================================

def example_daily_report():
    """
    How to generate an automated daily report
    """
    from prediction_tracker import get_tracker
    import smtplib
    from email.mime.text import MIMEText
    
    tracker = get_tracker()
    
    # Get all tracked tickers
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'TSLA']
    
    report = "DAILY PREDICTION REPORT\n"
    report += "=" * 70 + "\n\n"
    
    for ticker in tickers:
        metrics = tracker.storage.get_performance_metrics(ticker, days=7)
        
        if metrics:
            report += f"{ticker}:\n"
            report += f"  Accuracy: {metrics.get('accuracy_percent', 0)}%\n"
            report += f"  Accuracy (Bullish): {metrics.get('bullish_accuracy', 0)}%\n"
            report += f"  Accuracy (Bearish): {metrics.get('bearish_accuracy', 0)}%\n"
            report += f"  Avg Return: {metrics.get('avg_return_percent', 0)}%\n"
            report += f"  Predictions: {metrics.get('total_predictions', 0)}\n\n"
    
    # Add recommendations
    report += "\nTOP RECOMMENDATIONS:\n"
    analysis = tracker.analyze_failed_predictions()
    for i, rec in enumerate(analysis.get('recommendations', [])[:5], 1):
        report += f"{i}. {rec}\n"
    
    print(report)
    
    # Optional: Send via email
    # send_email_report(report)


# ============================================================================
# EXAMPLE 4: Improvement Tracking
# ============================================================================

def example_improvement_tracking():
    """
    How to track improvements over time
    """
    from prediction_tracker import get_tracker
    import json
    from datetime import datetime
    
    tracker = get_tracker()
    
    # Generate and save current metrics
    metrics = tracker.storage.get_performance_metrics('AAPL', days=30)
    
    improvement_log = {
        'date': datetime.now().isoformat(),
        'ticker': 'AAPL',
        'metrics': metrics,
        'changes_made': [
            "Increased RSI overbought threshold from 70 to 75",
            "Added volatility filter to avoid low-liquidity periods",
        ],
        'expected_impact': "Reduce false bullish signals by 10-15%"
    }
    
    with open('improvement_log.jsonl', 'a') as f:
        f.write(json.dumps(improvement_log) + '\n')
    
    print(f"✅ Logged improvement: {improvement_log['date']}")
    print(f"   Current accuracy: {metrics.get('accuracy_percent', 0)}%")


# ============================================================================
# EXAMPLE 5: Backtesting Against Predictions
# ============================================================================

def example_backtest_comparison():
    """
    How to backtest current model vs previous predictions
    """
    from prediction_tracker import get_tracker
    import yfinance as yf
    
    tracker = get_tracker()
    ticker = 'AAPL'
    
    # Get all past predictions for this ticker
    predictions = tracker.storage.get_recent_predictions(ticker, days=90)
    
    print(f"\nBACKTEST ANALYSIS FOR {ticker}")
    print("=" * 70)
    
    total_predictions = len(predictions)
    correct = 0
    profitable = 0
    
    for pred in predictions:
        # Get price when prediction was made
        pred_date = pd.to_datetime(pred['timestamp']).date()
        
        # Get price X days later
        future_date = pred_date + pd.Timedelta(days=7)
        
        data = yf.download(ticker, start=pred_date, end=future_date, progress=False)
        
        if len(data) > 1:
            entry_price = data['Close'].iloc[0]
            exit_price = data['Close'].iloc[-1]
            
            # Was prediction correct direction?
            direction = 'BULLISH' if exit_price > entry_price else 'BEARISH'
            was_correct = direction == pred['prediction']
            
            if was_correct:
                correct += 1
            
            # Was it profitable?
            profit = ((exit_price - entry_price) / entry_price) * 100
            if profit > 0:
                profitable += 1
            
            print(f"\n{pred['timestamp'][:10]} | {pred['prediction']:7} | "
                  f"Entry: ${entry_price:.2f} | Exit: ${exit_price:.2f} | "
                  f"Return: {profit:+.2f}%")
    
    accuracy = (correct / total_predictions * 100) if total_predictions > 0 else 0
    profit_rate = (profitable / total_predictions * 100) if total_predictions > 0 else 0
    
    print("\n" + "=" * 70)
    print(f"Total Predictions: {total_predictions}")
    print(f"Correct Direction: {correct} ({accuracy:.1f}%)")
    print(f"Profitable Exits: {profitable} ({profit_rate:.1f}%)")


# ============================================================================
# Run Examples
# ============================================================================

if __name__ == "__main__":
    print("PREDICTION TRACKING SYSTEM - EXAMPLES\n")
    print("Choose an example to run:\n")
    print("1. Main.py Integration")
    print("2. Dashboard Integration (Streamlit)")
    print("3. Daily Report Generation")
    print("4. Improvement Tracking")
    print("5. Backtest Comparison")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == "1":
        example_main_integration()
    elif choice == "2":
        example_dashboard_integration()
    elif choice == "3":
        example_daily_report()
    elif choice == "4":
        example_improvement_tracking()
    elif choice == "5":
        example_backtest_comparison()
    else:
        print("Invalid choice")
