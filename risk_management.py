"""
Risk Management Module
Calculates stop-loss levels, profit targets, and position sizing.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


class RiskManager:
    """Manage risk through stop-loss, targets, and position sizing."""
    
    def __init__(self, df: pd.DataFrame, current_price: float, atr: float):
        """
        Initialize risk manager.
        
        Args:
            df: OHLCV DataFrame
            current_price: Current stock price
            atr: Average True Range value
        """
        self.df = df
        self.current_price = current_price
        self.atr = atr if atr > 0 else current_price * 0.02  # Default to 2% if ATR is 0
        
    def calculate_stop_loss_and_targets(
        self, 
        direction: str, 
        risk_percent: float = 2.0,
        min_reward_risk_ratio: float = 2.0
    ) -> Dict:
        """
        Calculate stop-loss and profit targets based on ATR and risk-reward ratio.
        
        Args:
            direction: 'BULLISH' or 'BEARISH'
            risk_percent: Max risk percentage per trade (default 2%)
            min_reward_risk_ratio: Minimum reward-to-risk ratio (default 2:1)
            
        Returns:
            Dictionary with stop-loss and target levels
        """
        
        if direction == 'BULLISH':
            # For long trades: stop below recent support, use ATR * 1.5
            stop_loss = self.current_price - (self.atr * 1.5)
            risk_distance = self.current_price - stop_loss
            
            # Calculate targets (2:1 and 3:1 reward-risk)
            target_1 = self.current_price + (risk_distance * min_reward_risk_ratio)
            target_2 = self.current_price + (risk_distance * (min_reward_risk_ratio + 1.0))
            
            direction_label = "LONG"
            
        else:  # BEARISH
            # For short trades: stop above recent resistance, use ATR * 1.5
            stop_loss = self.current_price + (self.atr * 1.5)
            risk_distance = stop_loss - self.current_price
            
            # Calculate targets (2:1 and 3:1 reward-risk)
            target_1 = self.current_price - (risk_distance * min_reward_risk_ratio)
            target_2 = self.current_price - (risk_distance * (min_reward_risk_ratio + 1.0))
            
            direction_label = "SHORT"
        
        # Position sizing
        account_risk_amount = self.current_price * (risk_percent / 100)
        position_size = account_risk_amount / abs(risk_distance) if risk_distance != 0 else 1.0
        
        return {
            'direction': direction_label,
            'entry_price': self.current_price,
            'stop_loss': round(stop_loss, 2),
            'target_1': round(target_1, 2),
            'target_2': round(target_2, 2),
            'risk_distance': round(risk_distance, 2),
            'reward_distance_1': round(abs(target_1 - self.current_price), 2),
            'reward_distance_2': round(abs(target_2 - self.current_price), 2),
            'reward_risk_ratio_1': round(abs(target_1 - self.current_price) / risk_distance, 2) if risk_distance != 0 else 0,
            'reward_risk_ratio_2': round(abs(target_2 - self.current_price) / risk_distance, 2) if risk_distance != 0 else 0,
            'position_size_percent': round(position_size * 100, 2),
            'atr_used': round(self.atr, 2)
        }
    
    def calculate_breakeven_and_trailing_stop(
        self,
        profit_target: float,
        initial_stop: float
    ) -> Dict:
        """
        Calculate breakeven stop and trailing stop levels.
        
        Args:
            profit_target: First profit target price
            initial_stop: Initial stop-loss price
            
        Returns:
            Dictionary with stop management levels
        """
        
        breakeven_point = self.current_price
        
        # Trailing stop: ATR-based (move stop by 1 ATR when target is hit)
        trailing_stop = profit_target - self.atr
        
        # Risk-adjusted stop: halfway to target
        midpoint_stop = self.current_price + ((profit_target - self.current_price) / 2)
        
        return {
            'breakeven_point': round(breakeven_point, 2),
            'trailing_stop_at_target': round(trailing_stop, 2),
            'midpoint_stop': round(midpoint_stop, 2),
            'initial_stop': round(initial_stop, 2),
            'stop_progression': [
                round(initial_stop, 2),
                round(midpoint_stop, 2),
                round(trailing_stop, 2)
            ],
            'interpretation': (
                "Move stop-loss to breakeven after 30% move towards target. "
                "Use trailing stop (ATR-based) above first target. "
                "Secure profits progressively."
            )
        }
    
    def analyze_risk_reward_profile(self, targets: Dict) -> Dict:
        """
        Comprehensive risk-reward analysis.
        
        Args:
            targets: Dictionary from calculate_stop_loss_and_targets
            
        Returns:
            Dictionary with detailed analysis
        """
        
        entry = targets['entry_price']
        stop = targets['stop_loss']
        target_1 = targets['target_1']
        target_2 = targets['target_2']
        
        if targets['direction'] == 'LONG':
            total_risk = entry - stop
            reward_1 = target_1 - entry
            reward_2 = target_2 - entry
            win_probability_needed = abs(stop - entry) / (abs(target_1 - entry) + abs(stop - entry))
        else:  # SHORT
            total_risk = stop - entry
            reward_1 = entry - target_1
            reward_2 = entry - target_2
            win_probability_needed = abs(stop - entry) / (abs(target_1 - entry) + abs(stop - entry))
        
        expected_value_target1 = (reward_1 - total_risk) if reward_1 > total_risk else (total_risk - reward_1)
        expected_value_target2 = (reward_2 - total_risk) if reward_2 > total_risk else (total_risk - reward_2)
        
        return {
            'total_risk_per_trade': round(total_risk, 2),
            'reward_at_target_1': round(reward_1, 2),
            'reward_at_target_2': round(reward_2, 2),
            'rr_ratio_target_1': round(reward_1 / total_risk, 2) if total_risk != 0 else 0,
            'rr_ratio_target_2': round(reward_2 / total_risk, 2) if total_risk != 0 else 0,
            'win_probability_needed_pct': round(win_probability_needed * 100, 1),
            'expected_value_target_1': round(expected_value_target1, 2),
            'expected_value_target_2': round(expected_value_target2, 2),
            'trade_quality': 'EXCELLENT' if reward_1 / total_risk >= 2.5 else 
                           'GOOD' if reward_1 / total_risk >= 2.0 else
                           'ACCEPTABLE' if reward_1 / total_risk >= 1.5 else 'POOR'
        }
    
    def get_support_resistance_levels(self, lookback: int = 50) -> Tuple[float, float]:
        """
        Identify recent support and resistance levels.
        
        Args:
            lookback: Number of bars to analyze
            
        Returns:
            Tuple of (support, resistance)
        """
        recent_data = self.df.tail(lookback)
        
        support = recent_data['low'].min()
        resistance = recent_data['high'].max()
        
        # Refine to recent levels (last 20 bars)
        recent_20 = self.df.tail(20)
        recent_support = recent_20['low'].min()
        recent_resistance = recent_20['high'].max()
        
        return {
            'recent_support': round(recent_support, 2),
            'recent_resistance': round(recent_resistance, 2),
            'longer_term_support': round(support, 2),
            'longer_term_resistance': round(resistance, 2),
            'current_price': round(self.current_price, 2),
            'distance_to_support_pct': round(
                ((self.current_price - recent_support) / self.current_price) * 100, 2
            ),
            'distance_to_resistance_pct': round(
                ((recent_resistance - self.current_price) / self.current_price) * 100, 2
            )
        }
