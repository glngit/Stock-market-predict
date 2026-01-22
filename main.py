"""
Main Application Module
Orchestrates the entire stock prediction pipeline.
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
from deep_analysis import perform_deep_analysis

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class StockPredictionSystem:
    """Main orchestrator for stock prediction system."""
    
    def __init__(self, ticker: str, period: str = '5d', interval: str = '1h'):
        """
        Initialize the prediction system for INTRADAY TRADING.
        
        Args:
            ticker: Stock symbol (e.g., 'AAPL')
            period: Time period for intraday (e.g., '5d', '1mo') - default 5 days
            interval: Candle interval ('1m', '5m', '15m', '1h') - default 1 hour
        """
        self.ticker = ticker.upper()
        self.period = period
        self.interval = interval
        self.results = {}
        self.deep_analysis = False  # Enable deep thinking mode
    
    def enable_deep_analysis(self):
        """Enable deep thinking mode for more accurate results."""
        self.deep_analysis = True
        if self.results:
            print("ℹ️  Deep Analysis Mode ENABLED")
        
        
    def run_analysis(self, verbose: bool = True) -> Optional[dict]:
        """
        Run complete analysis pipeline.
        
        Args:
            verbose: Print detailed analysis
            
        Returns:
            Dictionary with complete analysis results
        """
        
        try:
            # Step 1: Load Data
            if verbose:
                print(f"\n{'='*60}")
                print(f"STOCK PREDICTION SYSTEM - {self.ticker}")
                print(f"{'='*60}\n")
                print("[1/6] Loading historical data...")
            
            loader = StockDataLoader(self.ticker)
            df, success = loader.fetch_data(self.period, self.interval)
            
            if not success or df is None:
                print(f"❌ Failed to load data for {self.ticker}")
                return None
            
            multi_frame = loader.get_multiframe_data()
            current_price = loader.get_latest_price()
            volatility = loader.get_volatility()
            
            if verbose:
                print(f"✓ Loaded {len(df)} days of data")
                print(f"  Current Price: ${current_price:.2f}")
                print(f"  Volatility (Annual): {volatility*100:.2f}%")
            
            # Step 2: Calculate Technical Indicators
            if verbose:
                print("\n[2/6] Calculating technical indicators...")
            
            indicators = TechnicalIndicators(df)
            all_indicators = indicators.calculate_all_indicators()
            
            trend_analysis = indicators.analyze_trend()
            momentum_analysis = indicators.analyze_momentum()
            volatility_analysis = indicators.analyze_volatility_and_levels()
            
            if verbose:
                print(f"✓ Trend: {trend_analysis['trend']}")
                print(f"✓ Momentum: {momentum_analysis['macd_signal_text']}")
                print(f"✓ RSI Level: {momentum_analysis['rsi']:.1f}")
            
            # Step 3: Sentiment Analysis
            if verbose:
                print("\n[3/6] Analyzing market sentiment...")
            
            sentiment = SentimentAnalyzer(df)
            sentiment_data = sentiment.calculate_composite_sentiment()
            
            if verbose:
                print(f"✓ Overall Sentiment: {sentiment_data['overall_sentiment']}")
                print(f"✓ Composite Score: {sentiment_data['composite_score']:.2f}")
            
            # Step 4: Train Prediction Models
            if verbose:
                print("\n[4/6] Training prediction models...")
            
            model = PredictionModel(df, all_indicators)
            training_results = model.train_models()
            
            if 'error' not in training_results:
                if verbose:
                    print(f"✓ RF Accuracy: {training_results['random_forest_accuracy']:.3f}")
                    print(f"✓ GB Accuracy: {training_results['gradient_boosting_accuracy']:.3f}")
            
            # Step 5: Make Prediction
            if verbose:
                print("\n[5/6] Making prediction...")
            
            prediction = model.predict(use_trained_models=True)
            
            if verbose:
                print(f"✓ Direction: {prediction['direction']}")
                print(f"✓ Confidence: {prediction['combined_confidence']:.1f}%")
            
            # DEEP ANALYSIS (if enabled)
            deep_results = None
            if self.deep_analysis:
                deep_results = perform_deep_analysis(df, all_indicators, prediction)
                
                if verbose:
                    print(f"\n✓ Original Confidence: {prediction['combined_confidence']:.1f}%")
                    print(f"✓ Adjusted Confidence: {deep_results['adjusted_confidence']:.1f}%")
                    print(f"✓ Recommendation: {deep_results['recommendation']}")
                
                # Update prediction with adjusted confidence
                prediction['original_confidence'] = prediction['combined_confidence']
                prediction['combined_confidence'] = deep_results['adjusted_confidence']
                prediction['recommendation'] = deep_results['recommendation']
                prediction['deep_analysis'] = deep_results
            
            # Step 6: Calculate Risk Management
            if verbose:
                print("\n[6/6] Calculating risk management levels...")
            
            atr = all_indicators['atr'].iloc[-1]
            risk_mgr = RiskManager(df, current_price, atr)
            
            risk_targets = risk_mgr.calculate_stop_loss_and_targets(
                direction=prediction['direction'],
                risk_percent=2.0,
                min_reward_risk_ratio=2.0
            )
            
            risk_analysis = risk_mgr.analyze_risk_reward_profile(risk_targets)
            support_resistance = risk_mgr.get_support_resistance_levels()
            
            if verbose:
                print(f"✓ Entry: ${risk_targets['entry_price']:.2f}")
                print(f"✓ Stop Loss: ${risk_targets['stop_loss']:.2f}")
                print(f"✓ Target 1: ${risk_targets['target_1']:.2f}")
                print(f"✓ Target 2: ${risk_targets['target_2']:.2f}")
            
            # Compile final results
            self.results = {
                'ticker': self.ticker,
                'timestamp': datetime.now().isoformat(),
                'current_price': current_price,
                'data_points': len(df),
                'volatility_annual': volatility,
                
                # Trend & Momentum
                'trend': trend_analysis,
                'momentum': momentum_analysis,
                'volatility_technical': volatility_analysis,
                
                # Sentiment
                'sentiment': sentiment_data,
                
                # Model Training
                'model_training': training_results,
                
                # Prediction
                'prediction': prediction,
                
                # Risk Management
                'risk_targets': risk_targets,
                'risk_analysis': risk_analysis,
                'support_resistance': support_resistance,
            }
            
            return self.results
            
        except Exception as e:
            logger.error(f"Error in analysis pipeline: {str(e)}")
            if verbose:
                print(f"\n❌ Error: {str(e)}")
            return None
    
    def print_report(self):
        """Print formatted trading report."""
        
        if not self.results:
            print("❌ No analysis results available. Run run_analysis() first.")
            return
        
        r = self.results
        
        # Main report
        print(f"\n{'='*70}")
        print(f"TRADING PREDICTION REPORT - {r['ticker']}")
        print(f"{'='*70}\n")
        
        print(f"Generated: {r['timestamp']}")
        print(f"Data Points Analyzed: {r['data_points']} days\n")
        
        # Current Market State
        print(f"{'-'*70}")
        print("CURRENT MARKET STATE")
        print(f"{'-'*70}")
        print(f"Current Price:        ${r['current_price']:.2f}")
        print(f"Volatility (Annual):  {r['volatility_annual']*100:.2f}%\n")
        
        # Trend Analysis
        trend = r['trend']
        print(f"{'-'*70}")
        print("TREND ANALYSIS")
        print(f"{'-'*70}")
        print(f"Trend Direction:      {trend['trend']}")
        print(f"Price vs EMA(5):      {'ABOVE' if trend['price_above_ema5'] else 'BELOW'}")
        print(f"Price vs EMA(10):     {'ABOVE' if trend['price_above_ema10'] else 'BELOW'}")
        print(f"Price vs EMA(20):     {'ABOVE' if trend['price_above_ema20'] else 'BELOW'}")
        print(f"EMA(5):               ${trend['ema_5']:.2f}")
        print(f"EMA(10):              ${trend['ema_10']:.2f}")
        print(f"EMA(20):              ${trend['ema_20']:.2f}")
        
        # Momentum Analysis
        momentum = r['momentum']
        print(f"{'-'*70}")
        print("MOMENTUM ANALYSIS")
        print(f"{'-'*70}")
        print(f"RSI(14):              {momentum['rsi']:.1f} - {momentum['rsi_signal']}")
        print(f"MACD:                 {momentum['macd_signal_text']}")
        print(f"MACD Value:           {momentum['macd']:.4f}")
        print(f"MACD Signal:          {momentum['macd_signal']:.4f}\n")
        
        # Volatility & Levels
        vol = r['volatility_technical']
        print(f"{'-'*70}")
        print("VOLATILITY & SUPPORT/RESISTANCE")
        print(f"{'-'*70}")
        print(f"ATR(14):              ${vol['atr']:.2f}")
        print(f"Bollinger Bands:      Upper ${vol['bb_upper']:.2f}")
        print(f"                      Middle ${vol['bb_middle']:.2f}")
        print(f"                      Lower ${vol['bb_lower']:.2f}")
        print(f"BB Position:          {vol['bb_signal']}\n")
        
        sr = r['support_resistance']
        print(f"Recent Support:       ${sr['recent_support']:.2f}")
        print(f"Recent Resistance:    ${sr['recent_resistance']:.2f}")
        print(f"Distance to Support:  {sr['distance_to_support_pct']:.2f}%")
        print(f"Distance to Resistance: {sr['distance_to_resistance_pct']:.2f}%\n")
        
        # Sentiment Analysis
        sentiment = r['sentiment']
        print(f"{'-'*70}")
        print("SENTIMENT ANALYSIS")
        print(f"{'-'*70}")
        print(f"Overall Sentiment:    {sentiment['overall_sentiment']}")
        print(f"Composite Score:      {sentiment['composite_score']:.2f}")
        print(f"Volume Trend:         {sentiment['volume_analysis']['volume_trend']}")
        print(f"Price Action:         {sentiment['price_action']['price_action_signal']}")
        print(f"Volatility Expansion: {sentiment['volatility_analysis']['volatility_signal']}\n")
        
        # Prediction
        pred = r['prediction']
        print(f"{'-'*70}")
        print("PREDICTION")
        print(f"{'-'*70}")
        print(f"Predicted Direction:  {pred['direction']}")
        print(f"Confidence Score:     {pred['combined_confidence']:.1f}%")
        print(f"  → Technical:        {pred['technical_confidence']:.1f}%")
        print(f"  → ML Models:        {pred['ml_confidence']:.1f}%")
        print(f"Confidence Level:     {pred['prediction_strength']}\n")
        
        # Risk Management
        rt = r['risk_targets']
        print(f"{'-'*70}")
        print("TRADE SETUP - RISK MANAGEMENT")
        print(f"{'-'*70}")
        print(f"Trade Direction:      {rt['direction']} {'↑' if rt['direction'] == 'LONG' else '↓'}")
        print(f"Entry Price:          ${rt['entry_price']:.2f}")
        print(f"Stop Loss:            ${rt['stop_loss']:.2f} (Risk: ${rt['risk_distance']:.2f})")
        print(f"Target 1:             ${rt['target_1']:.2f} (R/R: {rt['reward_risk_ratio_1']}:1)")
        print(f"Target 2:             ${rt['target_2']:.2f} (R/R: {rt['reward_risk_ratio_2']}:1)\n")
        
        ra = r['risk_analysis']
        print(f"Risk-Reward Analysis:")
        print(f"  Trade Quality:      {ra['trade_quality']}")
        print(f"  Win Probability:    {ra['win_probability_needed_pct']:.1f}%")
        print(f"  Expected Value T1:  ${ra['expected_value_target_1']:.2f}\n")
        
        # Reasoning Summary
        print(f"{'-'*70}")
        print("REASONING SUMMARY")
        print(f"{'-'*70}")
        
        reasons = []
        
        # Trend reason
        reasons.append(f"• Trend: {trend['trend']} - Price is {'above' if trend['price_above_ema20'] else 'below'} "
                      f"key moving averages (EMA20/50/200)")
        
        # Momentum reason
        reasons.append(f"• Momentum: {momentum['rsi_signal']} RSI ({momentum['rsi']:.1f}) and {momentum['macd_signal_text']} MACD")
        
        # Sentiment reason
        reasons.append(f"• Sentiment: {sentiment['overall_sentiment']} - {sentiment['volume_analysis']['volume_trend']} volume, "
                      f"{sentiment['price_action']['price_action_signal']} price action")
        
        # Risk reason
        reasons.append(f"• Risk/Reward: {ra['trade_quality']} setup with {rt['reward_risk_ratio_1']}:1 reward-to-risk ratio")
        
        for reason in reasons:
            print(reason)
        
        # Trading Values
        print(f"\n{'-'*70}")
        print("TRADING VALUES")
        print(f"{'-'*70}")
        print(f"Entry Price:          ${rt['entry_price']:.2f}")
        print(f"Stop Loss:            ${rt['stop_loss']:.2f}")
        print(f"Exit Target 1:        ${rt['target_1']:.2f} (Exit 50% position)")
        print(f"Exit Target 2:        ${rt['target_2']:.2f} (Exit remaining)")
        
        print(f"\n{'='*70}")
        print("⚠️  DISCLAIMER")
        print(f"{'='*70}")
        print("This prediction is based on historical analysis and technical indicators.")
        print("It is NOT financial advice and carries significant risk.")
        print("Always perform your own due diligence and consult a financial advisor.")
        print("Past performance does not guarantee future results.\n")


def main():
    """Main entry point for INTRADAY trading analysis."""
    
    try:
        # Get stock ticker from user
        if len(sys.argv) > 1:
            ticker = sys.argv[1]
        else:
            ticker = input("Enter stock ticker (e.g., AAPL, MSFT, TSLA): ").strip().upper()
        
        if not ticker:
            print("❌ No ticker provided")
            return
        
        # Get optional period (default: 5d for intraday)
        period = "5d"
        if len(sys.argv) > 2:
            period = sys.argv[2]
        
        # Get optional interval (default: 1h for intraday)
        interval = "1h"
        if len(sys.argv) > 3:
            interval = sys.argv[3]
        
        # Run analysis
        system = StockPredictionSystem(ticker, period=period, interval=interval)
        results = system.run_analysis(verbose=True)
        
        if results:
            system.print_report()
        
    except KeyboardInterrupt:
        print("\n\nAnalysis cancelled by user.")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        print(f"❌ Fatal error: {str(e)}")


if __name__ == "__main__":
    main()
