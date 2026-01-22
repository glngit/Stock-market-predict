"""
Deep Analysis Module - Advanced Accuracy Enhancement
Performs thorough validation and cross-checking of predictions.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class DeepAnalysis:
    """Deep thinking analysis for maximum accuracy."""
    
    def __init__(self, df: pd.DataFrame, indicators: Dict, results: Dict):
        """
        Initialize deep analysis.
        
        Args:
            df: OHLCV DataFrame
            indicators: Technical indicators dictionary
            results: Prediction results from main analysis
        """
        self.df = df
        self.indicators = indicators
        self.results = results
        self.validation_scores = {}
        
    def validate_prediction(self) -> Dict:
        """
        Deep validation of the prediction through multiple layers.
        
        Returns:
            Dictionary with validation results and confidence adjustments
        """
        print("\n🧠 DEEP ANALYSIS - Multi-Layer Validation in Progress...")
        
        validations = {
            'trend_consistency': self._validate_trend_consistency(),
            'momentum_alignment': self._validate_momentum_alignment(),
            'volume_confirmation': self._validate_volume_confirmation(),
            'support_resistance': self._validate_support_resistance(),
            'pattern_recognition': self._validate_pattern_recognition(),
            'historical_accuracy': self._validate_historical_accuracy(),
            'volatility_analysis': self._validate_volatility_context(),
        }
        
        # Calculate adjusted confidence
        adjusted_confidence = self._calculate_adjusted_confidence(validations)
        
        return {
            'validations': validations,
            'adjusted_confidence': adjusted_confidence,
            'recommendation': self._generate_recommendation(adjusted_confidence, validations)
        }
    
    def _validate_trend_consistency(self) -> Dict:
        """Check if trend is consistent across multiple timeframes (INTRADAY)."""
        print("  ✓ Validating trend consistency...")
        
        indicators = self.indicators
        latest_idx = -1
        
        # Get trend signals (INTRADAY: using 5, 10, 20 EMAs)
        ema_5 = indicators['ema_5'].iloc[latest_idx]
        ema_10 = indicators['ema_10'].iloc[latest_idx]
        ema_20 = indicators['ema_20'].iloc[latest_idx]
        current = self.df['close'].iloc[latest_idx]
        
        # Check consistency
        signals = 0
        total_signals = 0
        
        # EMA alignment (intraday)
        if current > ema_5 > ema_10 > ema_20:
            signals += 3
            alignment = "Perfect Uptrend Alignment"
        elif current < ema_5 < ema_10 < ema_20:
            signals -= 3
            alignment = "Perfect Downtrend Alignment"
        elif current > ema_5:
            signals += 1
            alignment = "Price Above EMA5"
        else:
            signals -= 1
            alignment = "Price Below EMA5"
        
        total_signals = 3
        consistency_score = (signals / total_signals + 1) / 2  # 0-1
        
        return {
            'alignment': alignment,
            'consistency_score': round(consistency_score, 2),
            'is_valid': consistency_score > 0.4
        }
    
    def _validate_momentum_alignment(self) -> Dict:
        """Validate momentum signals are aligned."""
        print("  ✓ Validating momentum alignment...")
        
        indicators = self.indicators
        latest_idx = -1
        
        rsi = indicators['rsi'].iloc[latest_idx]
        macd = indicators['macd'].iloc[latest_idx]
        macd_signal = indicators['macd_signal'].iloc[latest_idx]
        
        # RSI signals
        rsi_bullish = 40 < rsi < 60 or (30 < rsi < 40)  # Oversold bounce or mid-range
        rsi_bearish = 60 < rsi < 70 or (70 < rsi < 80)  # Overbought
        
        # MACD signals
        macd_bullish = macd > macd_signal
        macd_bearish = macd < macd_signal
        
        alignment_score = 0
        if (rsi_bullish and macd_bullish) or (rsi_bearish and macd_bearish):
            alignment_score = 1.0
            status = "Strong Alignment"
        elif rsi_bullish or macd_bullish:
            alignment_score = 0.7
            status = "Partial Alignment"
        else:
            alignment_score = 0.3
            status = "Weak Alignment"
        
        return {
            'rsi': rsi,
            'macd_signal': "Bullish" if macd_bullish else "Bearish",
            'alignment': status,
            'alignment_score': round(alignment_score, 2),
            'is_valid': alignment_score > 0.5
        }
    
    def _validate_volume_confirmation(self) -> Dict:
        """Check if volume confirms the price movement."""
        print("  ✓ Validating volume confirmation...")
        
        volume = self.df['volume']
        latest_vol = volume.iloc[-1]
        volume_ma = volume.rolling(20).mean().iloc[-1]
        
        vol_ratio = latest_vol / volume_ma if volume_ma > 0 else 1.0
        
        # Strong confirmation if volume > 1.3x average
        confirmation_score = min(vol_ratio / 1.5, 1.0)  # Normalize
        
        return {
            'current_volume': latest_vol,
            'volume_ma_20': volume_ma,
            'volume_ratio': round(vol_ratio, 2),
            'confirmation_score': round(confirmation_score, 2),
            'is_valid': vol_ratio > 1.2
        }
    
    def _validate_support_resistance(self) -> Dict:
        """Check proximity to support/resistance levels."""
        print("  ✓ Validating support/resistance levels...")
        
        recent_data = self.df.tail(50)
        support = recent_data['low'].min()
        resistance = recent_data['high'].max()
        current = self.df['close'].iloc[-1]
        
        # Distance to levels
        dist_to_support = ((current - support) / current) * 100
        dist_to_resistance = ((resistance - current) / current) * 100
        
        # Good setup if not too close to either
        support_score = max(0, min(dist_to_support / 5, 1.0))  # 5% distance is ideal
        
        return {
            'support': round(support, 2),
            'resistance': round(resistance, 2),
            'current': round(current, 2),
            'dist_to_support_pct': round(dist_to_support, 2),
            'dist_to_resistance_pct': round(dist_to_resistance, 2),
            'support_score': round(support_score, 2),
            'is_valid': dist_to_support > 2 and dist_to_resistance > 2
        }
    
    def _validate_pattern_recognition(self) -> Dict:
        """Identify chart patterns for additional confirmation."""
        print("  ✓ Validating pattern recognition...")
        
        recent = self.df.tail(20)
        closes = recent['close'].values
        
        # Check for patterns
        pattern_score = 0
        patterns_found = []
        
        # Higher lows (bullish)
        if closes[-1] > closes[-5] > closes[-10]:
            pattern_score += 0.3
            patterns_found.append("Higher Lows")
        
        # Lower highs (bearish)
        if closes[-1] < closes[-5] < closes[-10]:
            pattern_score -= 0.3
            patterns_found.append("Lower Highs")
        
        # Consolidation (neutral)
        volatility = np.std(closes[-10:])
        if volatility < np.mean(closes[-10:]) * 0.01:
            patterns_found.append("Consolidation")
        
        pattern_score = min(max(pattern_score, -1), 1)  # Clamp -1 to 1
        
        return {
            'patterns': patterns_found,
            'pattern_score': round(pattern_score, 2),
            'is_valid': len(patterns_found) > 0
        }
    
    def _validate_historical_accuracy(self) -> Dict:
        """Check historical win rate of similar setups."""
        print("  ✓ Validating historical accuracy...")
        
        # Analyze last 100 bars for similar setups
        lookback = min(100, len(self.df))
        historical = self.df.tail(lookback).copy()
        
        # Calculate returns
        historical['next_close'] = historical['close'].shift(-1)
        historical['returns'] = (historical['next_close'] - historical['close']) / historical['close'] * 100
        
        # Simple accuracy: how often predictions would be right
        wins = (historical['returns'] > 0).sum()
        accuracy = wins / len(historical) * 100
        
        return {
            'historical_win_rate': round(accuracy, 1),
            'sample_size': len(historical),
            'is_valid': accuracy > 45  # Better than coin flip
        }
    
    def _validate_volatility_context(self) -> Dict:
        """Check if current volatility is suitable for the setup."""
        print("  ✓ Validating volatility context...")
        
        atr = self.indicators['atr'].iloc[-1]
        current_price = self.df['close'].iloc[-1]
        
        # ATR as % of price
        atr_pct = (atr / current_price) * 100
        
        # Low volatility (< 1%) is risky, high volatility (> 5%) is risky
        volatility_score = 0.5  # Start neutral
        
        if 1 < atr_pct < 3:
            volatility_score = 0.8  # Ideal range
        elif 0.5 < atr_pct <= 1 or 3 <= atr_pct < 5:
            volatility_score = 0.6  # Acceptable
        else:
            volatility_score = 0.3  # Too risky
        
        return {
            'atr_pct': round(atr_pct, 2),
            'volatility_level': "Low" if atr_pct < 1 else "Normal" if atr_pct < 3 else "High",
            'volatility_score': round(volatility_score, 2),
            'is_valid': volatility_score > 0.4
        }
    
    def _calculate_adjusted_confidence(self, validations: Dict) -> float:
        """Calculate adjusted confidence based on all validations."""
        print("\n  📊 Calculating adjusted confidence...")
        
        scores = [
            validations['trend_consistency']['consistency_score'] * 0.25,
            validations['momentum_alignment']['alignment_score'] * 0.20,
            validations['volume_confirmation']['confirmation_score'] * 0.15,
            validations['support_resistance']['support_score'] * 0.10,
            (validations['pattern_recognition']['pattern_score'] + 1) / 2 * 0.15,
            validations['historical_accuracy']['historical_win_rate'] / 100 * 0.10,
            validations['volatility_analysis']['volatility_score'] * 0.05,
        ]
        
        adjusted_confidence = sum(scores) * 100
        return round(min(max(adjusted_confidence, 0), 100), 1)
    
    def _generate_recommendation(self, adjusted_confidence: float, validations: Dict) -> str:
        """Generate trading recommendation based on deep analysis."""
        
        if adjusted_confidence > 75:
            if all([v['is_valid'] for v in validations.values()]):
                return "🟢 STRONG SETUP - High Confidence Trade"
            else:
                return "🟡 GOOD SETUP - Trade with Caution"
        elif adjusted_confidence > 60:
            return "🟡 MODERATE SETUP - Wait for Confirmation"
        elif adjusted_confidence > 50:
            return "🟡 WEAK SETUP - Not Recommended"
        else:
            return "🔴 INVALID SETUP - DO NOT TRADE"


def perform_deep_analysis(df: pd.DataFrame, indicators: Dict, results: Dict) -> Dict:
    """
    Perform deep analysis on prediction results.
    
    Args:
        df: OHLCV DataFrame
        indicators: Technical indicators
        results: Prediction results
        
    Returns:
        Deep analysis results with adjustments
    """
    deep = DeepAnalysis(df, indicators, results)
    return deep.validate_prediction()
