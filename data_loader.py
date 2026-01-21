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
        
    def fetch_data(self, period: str = "10y") -> Tuple[pd.DataFrame, bool]:
        """
        Fetch historical data for the stock.
        
        Args:
            period: Time period (e.g., "5y", "10y", "max")
            
        Returns:
            Tuple of (DataFrame, success_flag)
        """
        try:
            logger.info(f"Fetching {period} of data for {self.ticker}...")
            
            # Fetch data
            df = yf.download(self.ticker, period=period, progress=False)
            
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
            
            self.data['daily'] = df
            logger.info(f"Successfully loaded {len(df)} rows of data")
            
            return df, True
            
        except Exception as e:
            logger.error(f"Error fetching data: {str(e)}")
            return None, False
    
    def get_multiframe_data(self) -> Dict[str, pd.DataFrame]:
        """
        Create multi-timeframe data (daily, weekly, monthly).
        
        Returns:
            Dictionary with 'daily', 'weekly', 'monthly' DataFrames
        """
        if 'daily' not in self.data or self.data['daily'].empty:
            logger.error("Daily data not loaded. Call fetch_data() first.")
            return {}
        
        daily_df = self.data['daily'].copy()
        
        try:
            # Weekly resampling
            weekly_df = daily_df.resample('W').agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            }).dropna()
            
            # Monthly resampling
            monthly_df = daily_df.resample('M').agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            }).dropna()
            
            self.data['weekly'] = weekly_df
            self.data['monthly'] = monthly_df
            
            logger.info(f"Created multi-timeframe data - Daily: {len(daily_df)}, "
                       f"Weekly: {len(weekly_df)}, Monthly: {len(monthly_df)}")
            
            return self.data
            
        except Exception as e:
            logger.error(f"Error creating multi-timeframe data: {str(e)}")
            return {'daily': daily_df}
    
    def get_latest_price(self) -> Optional[float]:
        """Get the latest closing price."""
        if 'daily' in self.data and not self.data['daily'].empty:
            return self.data['daily']['close'].iloc[-1]
        return None
    
    def get_data(self, timeframe: str = 'daily') -> Optional[pd.DataFrame]:
        """Get data for specific timeframe."""
        return self.data.get(timeframe)
    
    def get_price_range(self, days: int = 252) -> Tuple[float, float]:
        """Get 1-year price range."""
        if 'daily' not in self.data:
            return None, None
        
        recent_data = self.data['daily'].tail(days)
        return recent_data['low'].min(), recent_data['high'].max()
    
    def get_volatility(self, period: int = 20) -> float:
        """Calculate historical volatility (annualized)."""
        if 'daily' not in self.data or len(self.data['daily']) < period:
            return 0.0
        
        returns = self.data['daily']['close'].pct_change()
        daily_vol = returns.rolling(period).std().iloc[-1]
        annual_vol = daily_vol * (252 ** 0.5)  # Annualize
        
        return annual_vol if annual_vol else 0.0
