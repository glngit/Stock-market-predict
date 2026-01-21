"""
Sentiment Analysis Module
Simulates market sentiment using technical indicators and volume analysis.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Analyze market sentiment using technical proxies and volume data."""
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize with OHLCV dataframe.
        
        Args:
            df: DataFrame with columns [open, high, low, close, volume]
        """
        self.df = df.copy()
        self.sentiment_signals = {}
        
    def analyze_volume_strength(self, short_ma: int = 5, long_ma: int = 20) -> Dict:
        """
        Analyze volume strength and spikes.
        
        Returns:
            Dictionary with volume analysis
        """
        volume_sma_short = self.df['volume'].rolling(window=short_ma).mean()
        volume_sma_long = self.df['volume'].rolling(window=long_ma).mean()
        
        latest_vol = self.df['volume'].iloc[-1]
        latest_vol_short_ma = volume_sma_short.iloc[-1]
        latest_vol_long_ma = volume_sma_long.iloc[-1]
        
        # Volume strength ratio
        if latest_vol_short_ma > 0:
            vol_ratio = latest_vol / latest_vol_short_ma
        else:
            vol_ratio = 1.0
        
        # Trend in volume
        if latest_vol_short_ma > latest_vol_long_ma:
            volume_trend = "INCREASING"
            volume_score = 0.3
        else:
            volume_trend = "DECREASING"
            volume_score = -0.2
        
        # Volume spike detection
        if vol_ratio > 1.5:
            volume_spike = True
            spike_score = 0.3
        else:
            volume_spike = False
            spike_score = 0.0
        
        return {
            'current_volume': latest_vol,
            'volume_ma_5': latest_vol_short_ma,
            'volume_ma_20': latest_vol_long_ma,
            'volume_ratio': vol_ratio,
            'volume_trend': volume_trend,
            'volume_score': volume_score,
            'volume_spike_detected': volume_spike,
            'spike_score': spike_score
        }
    
    def analyze_price_action(self) -> Dict:
        """
        Analyze price action patterns (strength of buying/selling).
        
        Returns:
            Dictionary with price action analysis
        """
        # Recent bars
        recent = self.df.tail(5)
        
        # Calculate buying and selling pressure
        green_bars = ((recent['close'] > recent['open']).sum() / len(recent)) * 100
        red_bars = ((recent['close'] < recent['open']).sum() / len(recent)) * 100
        
        # Strong closes (close near high)
        strong_closes = 0
        for idx in recent.index:
            high = recent.loc[idx, 'high']
            close = recent.loc[idx, 'close']
            if close > (high - (high - recent.loc[idx, 'low']) * 0.25):
                strong_closes += 1
        
        strong_close_pct = (strong_closes / len(recent)) * 100
        
        # Determine bullish/bearish bias
        if green_bars > 60 and strong_close_pct > 60:
            price_action_signal = "STRONG_BULLISH"
            price_action_score = 0.6
        elif green_bars > 50:
            price_action_signal = "BULLISH"
            price_action_score = 0.3
        elif red_bars > 60:
            price_action_signal = "BEARISH"
            price_action_score = -0.3
        elif red_bars > 50:
            price_action_signal = "WEAK"
            price_action_score = -0.2
        else:
            price_action_signal = "NEUTRAL"
            price_action_score = 0.0
        
        return {
            'green_bars_pct': green_bars,
            'red_bars_pct': red_bars,
            'strong_close_pct': strong_close_pct,
            'price_action_signal': price_action_signal,
            'price_action_score': price_action_score
        }
    
    def analyze_volatility_expansion(self, period: int = 20) -> Dict:
        """
        Detect volatility expansion (indicates potential major move).
        
        Returns:
            Dictionary with volatility expansion analysis
        """
        # Calculate ATR
        high = self.df['high']
        low = self.df['low']
        close = self.df['close'].shift(1)
        
        tr1 = high - low
        tr2 = abs(high - close)
        tr3 = abs(low - close)
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        # Compare current ATR to previous ATR
        latest_atr = atr.iloc[-1]
        prev_atr = atr.iloc[-period:].mean()
        
        if prev_atr > 0:
            atr_expansion = latest_atr / prev_atr
        else:
            atr_expansion = 1.0
        
        # Interpretation
        if atr_expansion > 1.2:
            volatility_signal = "EXPANDING"
            expansion_score = 0.4
            interpretation = "High volatility expansion - potential major move incoming"
        elif atr_expansion > 1.0:
            volatility_signal = "SLIGHTLY_EXPANDING"
            expansion_score = 0.1
            interpretation = "Mild volatility increase"
        else:
            volatility_signal = "CONTRACTING"
            expansion_score = -0.1
            interpretation = "Low volatility - consolidation phase"
        
        return {
            'current_atr': latest_atr,
            'avg_atr': prev_atr,
            'atr_expansion_ratio': atr_expansion,
            'volatility_signal': volatility_signal,
            'expansion_score': expansion_score,
            'interpretation': interpretation
        }
    
    def analyze_trend_strength(self) -> Dict:
        """
        Analyze strength of current trend using slope and consistency.
        
        Returns:
            Dictionary with trend strength analysis
        """
        # Get recent closing prices (last 10 days)
        recent_closes = self.df['close'].tail(10).values
        
        # Calculate trend using linear regression slope
        x = np.arange(len(recent_closes))
        coeffs = np.polyfit(x, recent_closes, 1)
        slope = coeffs[0]
        
        current_price = recent_closes[-1]
        
        # Normalize slope to percentage
        if current_price != 0:
            trend_strength_pct = (slope / current_price) * 100
        else:
            trend_strength_pct = 0
        
        # Consistency (how many bars follow the trend)
        if slope > 0:  # Uptrend
            consistent_bars = sum(1 for i in range(1, len(recent_closes)) 
                                if recent_closes[i] > recent_closes[i-1])
        else:  # Downtrend
            consistent_bars = sum(1 for i in range(1, len(recent_closes)) 
                                if recent_closes[i] < recent_closes[i-1])
        
        consistency_pct = (consistent_bars / (len(recent_closes) - 1)) * 100
        
        # Determine strength
        if abs(trend_strength_pct) > 1.0 and consistency_pct > 70:
            trend_strength = "VERY_STRONG"
            strength_score = 0.7
        elif abs(trend_strength_pct) > 0.5 and consistency_pct > 60:
            trend_strength = "STRONG"
            strength_score = 0.4
        elif consistency_pct > 50:
            trend_strength = "MODERATE"
            strength_score = 0.2
        else:
            trend_strength = "WEAK"
            strength_score = 0.0
        
        return {
            'slope': slope,
            'trend_strength_pct': trend_strength_pct,
            'consistency_pct': consistency_pct,
            'trend_strength': trend_strength,
            'strength_score': strength_score
        }
    
    def calculate_composite_sentiment(self) -> Dict:
        """
        Calculate composite sentiment score combining all signals.
        
        Returns:
            Dictionary with overall sentiment
        """
        volume_analysis = self.analyze_volume_strength()
        price_action = self.analyze_price_action()
        volatility = self.analyze_volatility_expansion()
        trend_strength = self.analyze_trend_strength()
        
        # Combine scores
        all_scores = [
            volume_analysis['volume_score'],
            volume_analysis['spike_score'],
            price_action['price_action_score'],
            volatility['expansion_score'],
            trend_strength['strength_score']
        ]
        
        composite_score = np.mean(all_scores)
        
        # Determine overall sentiment
        if composite_score > 0.3:
            overall_sentiment = "BULLISH"
        elif composite_score < -0.2:
            overall_sentiment = "BEARISH"
        else:
            overall_sentiment = "NEUTRAL"
        
        return {
            'volume_analysis': volume_analysis,
            'price_action': price_action,
            'volatility_analysis': volatility,
            'trend_strength': trend_strength,
            'composite_score': composite_score,
            'overall_sentiment': overall_sentiment,
            'score_breakdown': {
                'volume': volume_analysis['volume_score'],
                'price_action': price_action['price_action_score'],
                'volatility': volatility['expansion_score'],
                'trend_strength': trend_strength['strength_score']
            }
        }
