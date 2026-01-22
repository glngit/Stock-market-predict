"""
TradingView-style Interactive Dashboard for Stock Predictions.
Run with: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from main import StockPredictionSystem
import yfinance as yf
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Trading View - Stock Prediction", layout="wide")

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-container {
        background-color: #1e1e1e;
        padding: 15px;
        border-radius: 8px;
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("📊 TradingView - Stock Prediction System")

# Sidebar - Input
st.sidebar.header("⚙️ Configuration")
ticker = st.sidebar.text_input("Stock Ticker", "RELIANCE.NS", placeholder="e.g., RELIANCE.NS, AAPL")
period = st.sidebar.selectbox("Period", ["1y", "2y", "5y", "10y"], index=2)
deep_analysis = st.sidebar.checkbox("🧠 Deep Analysis (More Accurate)", value=True)

if st.sidebar.button("🔍 Analyze", use_container_width=True):
    
    with st.spinner("📊 Analyzing stock data..."):
        system = StockPredictionSystem(ticker, period=period)
        if deep_analysis:
            system.enable_deep_analysis()
        results = system.run_analysis(verbose=False)
    
    if results:
        st.session_state.results = results
        st.session_state.ticker = ticker
        st.session_state.period = period
        st.session_state.analysis_time = datetime.now()

# Display results if available
if 'results' in st.session_state:
    r = st.session_state.results
    rt = r['risk_targets']
    pred = r['prediction']
    
    # ============ ANALYSIS TIME ============
    if 'analysis_time' in st.session_state:
        st.caption(f"🕐 Analysis Time: {st.session_state.analysis_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # ============ TOP METRICS ============
    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("💰 Price", f"${r['current_price']:.2f}")
    with col2:
        direction_emoji = "🟢" if pred['direction'] == 'BULLISH' else "🔴" if pred['direction'] == 'BEARISH' else "🟡"
        st.metric(f"{direction_emoji} Prediction", pred['direction'])
    with col3:
        # Show original vs adjusted confidence if deep analysis was used
        if 'original_confidence' in pred:
            st.metric("📈 Confidence", f"{pred['combined_confidence']:.1f}%", 
                     delta=f"{pred['combined_confidence'] - pred['original_confidence']:.1f}%")
        else:
            st.metric("📈 Confidence", f"{pred['combined_confidence']:.1f}%")
    with col4:
        st.metric("📊 Volatility", f"{r['volatility_annual']*100:.2f}%")
    with col5:
        st.metric("📍 Data Points", f"{r['data_points']}")
    
    # Show deep analysis recommendation if available
    if 'recommendation' in pred:
        st.info(f"🎯 {pred['recommendation']}")
    
    # ============ CHART ============
    st.markdown("---")
    st.subheader("📈 Price Chart with Trading Levels")
    
    df = yf.download(st.session_state.ticker, period=st.session_state.period, progress=False)
    
    # Create candlestick chart
    fig = go.Figure()
    
    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='OHLC',
        increasing_line_color='green',
        decreasing_line_color='red'
    ))
    
    # Add trading levels
    fig.add_hline(y=rt['entry_price'], line_dash="dash", line_color="blue", 
                 line_width=2, annotation_text="ENTRY", annotation_position="right")
    fig.add_hline(y=rt['stop_loss'], line_dash="dash", line_color="red", 
                 line_width=2, annotation_text="STOP LOSS", annotation_position="right")
    fig.add_hline(y=rt['target_1'], line_dash="dash", line_color="lightgreen", 
                 line_width=2, annotation_text="TARGET 1", annotation_position="right")
    fig.add_hline(y=rt['target_2'], line_dash="dash", line_color="green", 
                 line_width=2, annotation_text="TARGET 2", annotation_position="right")
    
    fig.update_layout(
        title=f"{st.session_state.ticker} - {st.session_state.period}",
        yaxis_title="Price",
        xaxis_title="Date",
        template="plotly_dark",
        height=600,
        hovermode='x unified',
        xaxis_rangeslider_visible=False,
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # ============ TRADING LEVELS ============
    st.markdown("---")
    st.subheader("💰 Trading Setup")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Entry Price", f"${rt['entry_price']:.2f}", delta="Buy Here")
    with col2:
        st.metric("Stop Loss", f"${rt['stop_loss']:.2f}", delta=f"-${rt['risk_distance']:.2f}", delta_color="inverse")
    with col3:
        st.metric("Target 1", f"${rt['target_1']:.2f}", delta=f"+${rt['reward_distance_1']:.2f}")
    with col4:
        st.metric("Target 2", f"${rt['target_2']:.2f}", delta=f"+${rt['reward_distance_2']:.2f}")
    
    # ============ RISK-REWARD ============
    st.markdown("---")
    st.subheader("📊 Risk-Reward Analysis")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        ra = r['risk_analysis']
        st.info(f"**Trade Quality:** {ra['trade_quality']}")
        st.metric("R/R Ratio Target 1", f"{rt['reward_risk_ratio_1']}:1")
    with col2:
        st.info(f"**Win Probability:** {ra['win_probability_needed_pct']:.1f}%")
        st.metric("R/R Ratio Target 2", f"{rt['reward_risk_ratio_2']}:1")
    with col3:
        st.info(f"**Risk Per Trade:** ${ra['total_risk_per_trade']:.2f}")
        st.metric("Expected Value T1", f"${ra['expected_value_target_1']:.2f}")
    
    # ============ ANALYSIS ============
    st.markdown("---")
    st.subheader("🔍 Technical Analysis")
    
    col1, col2, col3, col4 = st.columns(4)
    
    trend = r['trend']
    momentum = r['momentum']
    sentiment = r['sentiment']
    
    with col1:
        st.write("**Trend (Intraday)**")
        st.success(trend['trend'])
        st.write(f"EMA5: ${trend['ema_5']:.2f}")
        st.write(f"EMA10: ${trend['ema_10']:.2f}")
        st.write(f"EMA20: ${trend['ema_20']:.2f}")
    
    with col2:
        st.write("**Momentum**")
        st.write(f"RSI: {momentum['rsi']:.1f}")
        st.write(f"Signal: {momentum['rsi_signal']}")
        st.write(f"MACD: {momentum['macd_signal_text']}")
    
    with col3:
        st.write("**Sentiment**")
        sent_color = "🟢" if sentiment['overall_sentiment'] == 'BULLISH' else "🔴" if sentiment['overall_sentiment'] == 'BEARISH' else "🟡"
        st.write(f"{sent_color} {sentiment['overall_sentiment']}")
        st.write(f"Volume: {sentiment['volume_analysis']['volume_trend']}")
    
    with col4:
        st.write("**Support/Resistance**")
        sr = r['support_resistance']
        st.write(f"Support: ${sr['recent_support']:.2f}")
        st.write(f"Resistance: ${sr['recent_resistance']:.2f}")
    
    # ============ DISCLAIMER ============
    st.markdown("---")
    st.warning("⚠️ **DISCLAIMER:** This is a prediction tool based on technical analysis. NOT financial advice. Always do your own due diligence and consult a financial advisor before trading.")

else:
    st.info("👈 Enter a stock ticker and click 'Analyze' to get started!")

st.sidebar.markdown("---")
st.sidebar.markdown("**About**")
st.sidebar.info("Stock Market Prediction System using ML, Technical Analysis & Sentiment")
