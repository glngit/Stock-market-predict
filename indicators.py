"""
Technical Indicators Module
Calculates all required technical indicators for price prediction.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


class TechnicalIndicators:
    """Calculate technical indicators for trading analysis."""
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize with OHLCV dataframe.
        
        Args:
            df: DataFrame with columns [open, high, low, close, volume]
        """
        self.df = df.copy()
        self.indicators = {}
        
    def calculate_ema(self, period: int = 20, column: str = 'close') -> pd.Series:
        """Calculate Exponential Moving Average."""
        return self.df[column].ewm(span=period, adjust=False).mean()
    
    def calculate_sma(self, period: int = 20, column: str = 'close') -> pd.Series:
        """Calculate Simple Moving Average."""
        return self.df[column].rolling(window=period).mean()
    
    def calculate_rsi(self, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index."""
        delta = self.df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_macd(self, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate MACD and signal line."""
        ema_fast = self.df['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = self.df['close'].ewm(span=slow, adjust=False).mean()
        
        macd = ema_fast - ema_slow
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        histogram = macd - signal_line
        
        return macd, signal_line, histogram
    
    def calculate_bollinger_bands(self, period: int = 20, std_dev: int = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate Bollinger Bands."""
        sma = self.df['close'].rolling(window=period).mean()
        std = self.df['close'].rolling(window=period).std()
        
        upper_band = sma + (std_dev * std)
        lower_band = sma - (std_dev * std)
        
        return upper_band, sma, lower_band
    
    def calculate_atr(self, period: int = 14) -> pd.Series:
        """Calculate Average True Range for volatility."""
        high = self.df['high']
        low = self.df['low']
        close = self.df['close'].shift(1)
        
        tr1 = high - low
        tr2 = abs(high - close)
        tr3 = abs(low - close)
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        return atr
    
    def calculate_volume_ma(self, period: int = 20) -> pd.Series:
        """Calculate Volume Moving Average."""
        return self.df['volume'].rolling(window=period).mean()
    
    def calculate_obv(self) -> pd.Series:
        """Calculate On-Balance Volume."""
        obv = (np.sign(self.df['close'].diff()) * self.df['volume']).fillna(0).cumsum()
        return obv
    
    def calculate_all_indicators(self) -> Dict:
        """Calculate all required indicators (INTRADAY optimized)."""
        try:
            # Shorter periods for intraday trading
            self.indicators['ema_5'] = self.calculate_ema(5)
            self.indicators['ema_10'] = self.calculate_ema(10)
            self.indicators['ema_20'] = self.calculate_ema(20)
            
            self.indicators['rsi'] = self.calculate_rsi(9)  # Shorter RSI period for intraday
            
            macd, signal, histogram = self.calculate_macd(fast=5, slow=13, signal=5)  # Intraday MACD
            self.indicators['macd'] = macd
            self.indicators['macd_signal'] = signal
            self.indicators['macd_histogram'] = histogram
            
            upper_bb, middle_bb, lower_bb = self.calculate_bollinger_bands(period=14, std_dev=2)
            self.indicators['bb_upper'] = upper_bb
            self.indicators['bb_middle'] = middle_bb
            self.indicators['bb_lower'] = lower_bb
            
            self.indicators['atr'] = self.calculate_atr(9)  # Shorter ATR for intraday
            self.indicators['volume_ma'] = self.calculate_volume_ma(10)
            self.indicators['obv'] = self.calculate_obv()
            
            logger.info("Successfully calculated intraday technical indicators")
            
            return self.indicators
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {str(e)}")
            return {}
    
    def get_indicator_dataframe(self) -> pd.DataFrame:
        """Return DataFrame with all indicators."""
        if not self.indicators:
            self.calculate_all_indicators()
        
        result_df = self.df.copy()
        for key, value in self.indicators.items():
            result_df[key] = value
        
        return result_df.dropna()
    
    def analyze_trend(self) -> Dict:
        """
        Analyze current trend using EMA crossovers (INTRADAY optimized).
        
        Returns:
            Dictionary with trend analysis
        """
        if not self.indicators:
            self.calculate_all_indicators()
        
        latest_idx = -1
        
        current_price = self.df['close'].iloc[latest_idx]
        ema_5 = self.indicators['ema_5'].iloc[latest_idx]
        ema_10 = self.indicators['ema_10'].iloc[latest_idx]
        ema_20 = self.indicators['ema_20'].iloc[latest_idx]
        
        # Determine trend for INTRADAY (using 5, 10, 20 EMAs)
        if ema_5 > ema_10 > ema_20 and current_price > ema_5:
            trend = "STRONG_UPTREND"
            trend_score = 1.0
        elif ema_5 > ema_10 > ema_20:
            trend = "UPTREND"
            trend_score = 0.75
        elif ema_5 < ema_10 < ema_20 and current_price < ema_5:
            trend = "STRONG_DOWNTREND"
            trend_score = -1.0
        elif ema_5 < ema_10 < ema_20:
            trend = "DOWNTREND"
            trend_score = -0.75
        else:
            trend = "SIDEWAYS"
            trend_score = 0.0
        
        return {
            'trend': trend,
            'trend_score': trend_score,
            'current_price': current_price,
            'ema_5': ema_5,
            'ema_10': ema_10,
            'ema_20': ema_20,
            'price_above_ema5': current_price > ema_5,
            'price_above_ema10': current_price > ema_10,
            'price_above_ema20': current_price > ema_20,
        }
    
    def analyze_momentum(self) -> Dict:
        """
        Analyze momentum using RSI and MACD.
        
        Returns:
            Dictionary with momentum analysis
        """
        if not self.indicators:
            self.calculate_all_indicators()
        
        latest_idx = -1
        
        rsi = self.indicators['rsi'].iloc[latest_idx]
        macd = self.indicators['macd'].iloc[latest_idx]
        macd_signal = self.indicators['macd_signal'].iloc[latest_idx]
        macd_histogram = self.indicators['macd_histogram'].iloc[latest_idx]
        
        # RSI interpretation
        if rsi > 70:
            rsi_signal = "OVERBOUGHT"
            rsi_score = -0.5
        elif rsi < 30:
            rsi_signal = "OVERSOLD"
            rsi_score = 0.5
        elif rsi > 50:
            rsi_signal = "STRONG"
            rsi_score = 0.25
        else:
            rsi_signal = "WEAK"
            rsi_score = -0.25
        
        # MACD interpretation
        if macd > macd_signal and macd_histogram > 0:
            macd_signal_text = "BULLISH"
            macd_score = 0.5
        elif macd < macd_signal and macd_histogram < 0:
            macd_signal_text = "BEARISH"
            macd_score = -0.5
        elif macd_histogram > 0:
            macd_signal_text = "BULLISH_MOMENTUM"
            macd_score = 0.25
        else:
            macd_signal_text = "BEARISH_MOMENTUM"
            macd_score = -0.25
        
        return {
            'rsi': rsi,
            'rsi_signal': rsi_signal,
            'rsi_score': rsi_score,
            'macd': macd,
            'macd_signal': macd_signal,
            'macd_histogram': macd_histogram,
            'macd_signal_text': macd_signal_text,
            'macd_score': macd_score,
            'combined_momentum_score': (rsi_score + macd_score) / 2
        }
    
    def analyze_volatility_and_levels(self) -> Dict:
        """
        Analyze volatility and support/resistance levels.
        
        Returns:
            Dictionary with volatility analysis
        """
        if not self.indicators:
            self.calculate_all_indicators()
        
        latest_idx = -1
        
        current_price = self.df['close'].iloc[latest_idx]
        atr = self.indicators['atr'].iloc[latest_idx]
        bb_upper = self.indicators['bb_upper'].iloc[latest_idx]
        bb_lower = self.indicators['bb_lower'].iloc[latest_idx]
        bb_middle = self.indicators['bb_middle'].iloc[latest_idx]
        
        # Bollinger Band position
        bb_range = bb_upper - bb_lower
        if bb_range > 0:
            bb_position = (current_price - bb_lower) / bb_range
        else:
            bb_position = 0.5
        
        if bb_position > 0.8:
            bb_signal = "NEAR_UPPER_BAND"
        elif bb_position < 0.2:
            bb_signal = "NEAR_LOWER_BAND"
        else:
            bb_signal = "MID_RANGE"
        
        return {
            'atr': atr,
            'bb_upper': bb_upper,
            'bb_lower': bb_lower,
            'bb_middle': bb_middle,
            'bb_position': bb_position,
            'bb_signal': bb_signal,
            'volatility_level': 'HIGH' if atr > (current_price * 0.02) else 'NORMAL'
        }
