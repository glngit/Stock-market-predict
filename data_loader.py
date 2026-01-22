"""
Data Loader Module
Fetches historical OHLCV data from yfinance with multi-timeframe support.
"""

import yfinance as yf
import pandas as pd
import logging
from datetime import datetime, timedelta
from typing import Dict, Tuple, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StockDataLoader:
    """Load and manage stock data from yfinance."""
    
    def __init__(self, ticker: str):
        self.ticker = ticker.upper()
        self.data = {}
        self.stock_info = None
        
    def fetch_data(self, period: str = "5d", interval: str = "1h") -> Tuple[pd.DataFrame, bool]:
        """
        Fetch historical data for the stock (INTRADAY TRADING).
        
        Args:
            period: Time period for intraday (e.g., "5d", "1mo") - default 5 days
            interval: Candle interval ("1m", "5m", "15m", "1h") - default 1 hour
            
        Returns:
            Tuple of (DataFrame, success_flag)
        """
        try:
            logger.info(f"Fetching {period} of {interval} candles for {self.ticker}...")
            
            # For intraday data, yfinance has a 730-day limit
            # If period is too large, automatically reduce it
            original_period = period
            if period in ["5y", "10y", "max"]:
                logger.warning(f"Intraday data limited to 730 days max. Adjusting from {period} to 1y")
                period = "1y"
            
            # Fetch data with intraday interval
            df = yf.download(self.ticker, period=period, interval=interval, progress=False)
            
            if df.empty:
                logger.error(f"No data found for ticker {self.ticker}")
                return None, False
            
            # Handle multi-index from yfinance
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            
            # Ensure columns are lowercase for consistency
            df.columns = df.columns.str.lower()
            
            # Rename columns
            df.rename(columns={
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'close': 'close',
                'adj close': 'close',
                'volume': 'volume'
            }, inplace=True)
            
            # Keep only required columns
            required_cols = ['open', 'high', 'low', 'close', 'volume']
            df = df[required_cols].copy()
            
            # Remove any NaN values
            df = df.dropna()
            
            if len(df) < 100:
                logger.warning(f"Limited data: only {len(df)} rows available")
            
            self.data['intraday'] = df
            logger.info(f"Successfully loaded {len(df)} intraday candles (interval: {interval})")
            
            return df, True
            
        except Exception as e:
            logger.error(f"Error fetching data: {str(e)}")
            return None, False
    
    def get_multiframe_data(self) -> Dict[str, pd.DataFrame]:
        """
        Create multi-timeframe data for intraday (1h, 4h timeframes).
        
        Returns:
            Dictionary with intraday timeframes
        """
        if 'intraday' not in self.data or self.data['intraday'].empty:
            logger.error("Intraday data not loaded. Call fetch_data() first.")
            return {}
        
        intraday_df = self.data['intraday'].copy()
        
        try:
            # For intraday, we mainly use the 1h timeframe
            # If needed, resample to 4h
            timeframes = {'1h': intraday_df}
            
            if len(intraday_df) > 5:  # Only if enough data for 4h
                four_h_df = intraday_df.resample('4H').agg({
                    'open': 'first',
                    'high': 'max',
                    'low': 'min',
                    'close': 'last',
                    'volume': 'sum'
                }).dropna()
                timeframes['4h'] = four_h_df
            
            self.data.update(timeframes)
            
            logger.info(f"Created intraday multi-timeframe data - {len(timeframes)} timeframes")
            
            return timeframes
            
        except Exception as e:
            logger.error(f"Error creating multi-timeframe data: {str(e)}")
            return {'1h': intraday_df}
    
    def get_latest_price(self) -> Optional[float]:
        """Get the latest closing price."""
        if 'intraday' in self.data and not self.data['intraday'].empty:
            return self.data['intraday']['close'].iloc[-1]
        return None
    
    def get_data(self, timeframe: str = 'intraday') -> Optional[pd.DataFrame]:
        """Get data for specific timeframe."""
        return self.data.get(timeframe)
    
    def get_price_range(self, days: int = 252) -> Tuple[float, float]:
        """Get 1-year price range."""
        if 'intraday' not in self.data:
            return None, None
        
        recent_data = self.data['intraday'].tail(days)
        return recent_data['low'].min(), recent_data['high'].max()
    
    def get_volatility(self, period: int = 20) -> float:
        """Calculate historical volatility (annualized)."""
        if 'intraday' not in self.data or len(self.data['intraday']) < period:
            return 0.0
        
        returns = self.data['intraday']['close'].pct_change()
        daily_vol = returns.rolling(period).std().iloc[-1]
        annual_vol = daily_vol * (252 ** 0.5)  # Annualize
        
        return annual_vol if annual_vol else 0.0
