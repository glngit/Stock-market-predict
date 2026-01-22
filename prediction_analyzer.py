"""
Prediction Analysis and Improvement Module
Analyzes failed predictions to identify weaknesses and suggests improvements.
"""

import json
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import yfinance as yf
from collections import defaultdict

logger = logging.getLogger(__name__)


class PredictionAnalyzer:
    """Analyze prediction performance and identify improvement opportunities."""
    
    def __init__(self, storage_dir: str = "prediction_history"):
        """
        Initialize analyzer.
        
        Args:
            storage_dir: Directory containing prediction history
        """
        self.storage_dir = Path(storage_dir)
        self.predictions_file = self.storage_dir / "predictions.jsonl"
        self.validation_file = self.storage_dir / "validations.csv"
        self.analysis_file = self.storage_dir / "analysis_report.json"
        
    def analyze_failed_predictions(self, ticker: Optional[str] = None,
                                  days: int = 90) -> Dict:
        """
        Analyze why predictions failed.
        
        Args:
            ticker: Analyze specific ticker
            days: Analyze last N days
            
        Returns:
            Analysis report with failure reasons
        """
        if not self.validation_file.exists():
            logger.warning("No validation data found")
            return {}
        
        df = pd.read_csv(self.validation_file)
        
        # Filter by date
        cutoff_date = datetime.now() - timedelta(days=days)
        df['validation_date'] = pd.to_datetime(df['validation_date'])
        df = df[df['validation_date'] >= cutoff_date]
        
        if ticker:
            df = df[df['ticker'] == ticker]
        
        # Get failed predictions
        failed = df[df['was_correct'] == False]
        
        if failed.empty:
            return {'message': 'No failed predictions found', 'total_analyzed': len(df)}
        
        # Analyze failure patterns
        analysis = {
            'total_predictions': len(df),
            'failed_predictions': len(failed),
            'failure_rate_percent': round(len(failed) / len(df) * 100, 2),
            'failure_patterns': self._identify_failure_patterns(failed),
            'low_confidence_failures': self._analyze_confidence_factor(failed),
            'timing_issues': self._analyze_timing_issues(failed),
            'direction_mismatches': self._analyze_direction_mismatches(failed),
            'recommendations': self._generate_recommendations(failed, df),
            'analysis_date': datetime.now().isoformat()
        }
        
        return analysis
    
    def _identify_failure_patterns(self, failed_df: pd.DataFrame) -> Dict:
        """Identify patterns in failed predictions."""
        patterns = {
            'false_bullish': len(failed_df[failed_df['predicted_direction'] == 'BULLISH']),
            'false_bearish': len(failed_df[failed_df['predicted_direction'] == 'BEARISH']),
            'avg_loss_on_failure': round(failed_df['price_change_percent'].mean(), 2),
            'worst_case_loss': round(failed_df['price_change_percent'].min(), 2),
            'best_case_on_failure': round(failed_df['price_change_percent'].max(), 2),
        }
        
        # Direction tendency
        false_bullish = failed_df[failed_df['predicted_direction'] == 'BULLISH']
        false_bearish = failed_df[failed_df['predicted_direction'] == 'BEARISH']
        
        if len(false_bullish) > 0:
            patterns['bullish_avg_actual_change'] = round(
                false_bullish['price_change_percent'].mean(), 2
            )
        
        if len(false_bearish) > 0:
            patterns['bearish_avg_actual_change'] = round(
                false_bearish['price_change_percent'].mean(), 2
            )
        
        return patterns
    
    def _analyze_confidence_factor(self, failed_df: pd.DataFrame) -> Dict:
        """Analyze if low confidence correlates with failures."""
        # Split into confidence tiers
        high_conf = failed_df[failed_df['confidence'] >= 70]
        med_conf = failed_df[(failed_df['confidence'] >= 50) & (failed_df['confidence'] < 70)]
        low_conf = failed_df[failed_df['confidence'] < 50]
        
        return {
            'high_confidence_failures': len(high_conf),
            'medium_confidence_failures': len(med_conf),
            'low_confidence_failures': len(low_conf),
            'avg_confidence_of_failures': round(failed_df['confidence'].mean(), 2),
            'max_confidence_of_failures': round(failed_df['confidence'].max(), 2),
            'min_confidence_of_failures': round(failed_df['confidence'].min(), 2),
        }
    
    def _analyze_timing_issues(self, failed_df: pd.DataFrame) -> Dict:
        """Analyze if timing (days held) affects failures."""
        if 'days_held' not in failed_df.columns:
            return {'note': 'Timing data not available'}
        
        return {
            'avg_days_until_failure': round(failed_df['days_held'].mean(), 1),
            'predictions_failed_same_day': len(failed_df[failed_df['days_held'] == 0]),
            'predictions_failed_within_3_days': len(failed_df[failed_df['days_held'] <= 3]),
            'predictions_failed_over_week': len(failed_df[failed_df['days_held'] > 7]),
        }
    
    def _analyze_direction_mismatches(self, failed_df: pd.DataFrame) -> Dict:
        """Analyze direction prediction accuracy issues."""
        total_failed = len(failed_df)
        
        bullish_fails = failed_df[failed_df['predicted_direction'] == 'BULLISH']
        bearish_fails = failed_df[failed_df['predicted_direction'] == 'BEARISH']
        
        mismatches = {
            'bullish_predictions_that_went_bearish': len(bullish_fails),
            'bearish_predictions_that_went_bullish': len(bearish_fails),
        }
        
        if len(bullish_fails) > 0:
            avg_bullish_loss = bullish_fails['price_change_percent'].mean()
            mismatches['bullish_avg_loss_percent'] = round(avg_bullish_loss, 2)
        
        if len(bearish_fails) > 0:
            avg_bearish_loss = bearish_fails['price_change_percent'].mean()
            mismatches['bearish_avg_loss_percent'] = round(avg_bearish_loss, 2)
        
        return mismatches
    
    def _generate_recommendations(self, failed_df: pd.DataFrame, 
                                 all_df: pd.DataFrame) -> List[str]:
        """Generate improvement recommendations."""
        recommendations = []
        
        # Check confidence threshold
        high_conf_fails = len(failed_df[failed_df['confidence'] >= 70])
        if high_conf_fails / len(failed_df) > 0.3:
            recommendations.append(
                "⚠️  Many high-confidence predictions failed. "
                "Review confidence calculation logic - may be overestimating certainty."
            )
        
        # Check if losses are systematic
        avg_loss = failed_df['price_change_percent'].mean()
        if avg_loss < -5:
            recommendations.append(
                f"⚠️  Average loss on failed predictions is {avg_loss:.2f}%. "
                "Consider reducing position size or tightening stop-loss triggers."
            )
        
        # Check directional bias
        bullish_fails = len(failed_df[failed_df['predicted_direction'] == 'BULLISH'])
        bearish_fails = len(failed_df[failed_df['predicted_direction'] == 'BEARISH'])
        
        if bullish_fails > bearish_fails * 2:
            recommendations.append(
                "⚠️  Bullish predictions failing more than bearish. "
                "Market trend might be shifting - review trend detection indicators."
            )
        elif bearish_fails > bullish_fails * 2:
            recommendations.append(
                "⚠️  Bearish predictions failing more than bullish. "
                "Market rally might be stronger than detected - review bearish conditions."
            )
        
        # Check timing issues
        if 'days_held' in failed_df.columns:
            same_day_fails = len(failed_df[failed_df['days_held'] == 0])
            if same_day_fails / len(failed_df) > 0.4:
                recommendations.append(
                    "⚠️  Many predictions fail on the same day. "
                    "Intraday volatility may be too high - consider longer holding periods."
                )
        
        # Recommend specific indicator adjustments
        recommendations.extend(self._recommend_indicator_adjustments(failed_df))
        
        # Performance trending
        if len(all_df) >= 10:
            recent_5 = all_df.tail(5)
            older_5 = all_df.iloc[-10:-5]
            
            recent_accuracy = (recent_5['was_correct'] == True).sum() / len(recent_5) * 100
            older_accuracy = (older_5['was_correct'] == True).sum() / len(older_5) * 100
            
            if recent_accuracy < older_accuracy:
                recommendations.append(
                    f"📉 Accuracy declining: {older_accuracy:.1f}% → {recent_accuracy:.1f}%. "
                    "Market conditions may be changing - retrain model with recent data."
                )
            else:
                recommendations.append(
                    f"📈 Accuracy improving: {older_accuracy:.1f}% → {recent_accuracy:.1f}%. "
                    "Recent adjustments are working!"
                )
        
        return recommendations if recommendations else ["✅ No critical issues detected"]
    
    def _recommend_indicator_adjustments(self, failed_df: pd.DataFrame) -> List[str]:
        """Recommend specific indicator adjustments."""
        recommendations = []
        
        # Example recommendations based on patterns
        if len(failed_df) > 0:
            # Check if predictions were too early
            avg_change = failed_df['price_change_percent'].mean()
            
            if avg_change > 0:  # Failed bearish predictions (market went up)
                recommendations.append(
                    "💡 Adjust RSI threshold: Bearish signals might be triggering too early. "
                    "Consider increasing RSI overbought threshold from 70 to 75."
                )
            elif avg_change < 0:  # Failed bullish predictions (market went down)
                recommendations.append(
                    "💡 Adjust EMA crossover: Bullish signals might be delayed. "
                    "Consider using faster EMA periods (10, 30 instead of 20, 50)."
                )
        
        return recommendations
    
    def identify_high_value_improvements(self) -> Dict:
        """Identify which improvements would have highest impact."""
        if not self.validation_file.exists():
            return {'message': 'No data available'}
        
        df = pd.read_csv(self.validation_file)
        
        # Analyze by different factors
        improvements = {
            'if_we_avoided_low_confidence_predictions': self._impact_of_confidence_filter(df),
            'if_we_tightened_stop_loss': self._impact_of_tighter_stops(df),
            'if_we_skipped_low_liquidity_hours': self._impact_of_timing_filter(df),
        }
        
        return improvements
    
    def _impact_of_confidence_filter(self, df: pd.DataFrame) -> Dict:
        """Calculate impact of filtering low confidence predictions."""
        high_conf = df[df['confidence'] >= 70]
        med_conf = df[df['confidence'] >= 60]
        
        high_accuracy = (high_conf['was_correct'] == True).sum() / len(high_conf) * 100 if len(high_conf) > 0 else 0
        med_accuracy = (med_conf['was_correct'] == True).sum() / len(med_conf) * 100 if len(med_conf) > 0 else 0
        
        return {
            'accuracy_at_70_percent_confidence_threshold': round(high_accuracy, 2),
            'predictions_retained': len(high_conf),
            'predictions_filtered_out': len(df) - len(high_conf),
            'accuracy_at_60_percent_confidence_threshold': round(med_accuracy, 2),
        }
    
    def _impact_of_tighter_stops(self, df: pd.DataFrame) -> Dict:
        """Calculate impact of tighter stop losses."""
        # This is a simplified analysis
        max_loss_in_failed = df[df['was_correct'] == False]['price_change_percent'].min()
        
        return {
            'current_worst_case_loss': round(max_loss_in_failed, 2),
            'recommended_stop_loss_tightness': f"{abs(max_loss_in_failed) * 0.5:.2f}%",
            'potential_prevented_losses': round(abs(max_loss_in_failed) * 0.5, 2),
        }
    
    def _impact_of_timing_filter(self, df: pd.DataFrame) -> Dict:
        """Calculate impact of avoiding certain market hours."""
        if 'days_held' not in df.columns:
            return {'note': 'Timing data not available'}
        
        same_day = df[df['days_held'] == 0]
        next_day_plus = df[df['days_held'] > 0]
        
        same_day_acc = (same_day['was_correct'] == True).sum() / len(same_day) * 100 if len(same_day) > 0 else 0
        next_acc = (next_day_plus['was_correct'] == True).sum() / len(next_day_plus) * 100 if len(next_day_plus) > 0 else 0
        
        return {
            'same_day_accuracy': round(same_day_acc, 2),
            'next_day_plus_accuracy': round(next_acc, 2),
            'accuracy_improvement_if_skipping_same_day': round(next_acc - same_day_acc, 2),
        }
    
    def save_analysis(self, analysis: Dict) -> None:
        """Save analysis report to file."""
        with open(self.analysis_file, 'w') as f:
            json.dump(analysis, f, indent=2)
        
        logger.info("Analysis report saved")
    
    def get_improvement_roadmap(self) -> Dict:
        """Generate an improvement roadmap."""
        analysis = self.analyze_failed_predictions()
        high_impact = self.identify_high_value_improvements()
        
        roadmap = {
            'current_status': analysis,
            'high_impact_improvements': high_impact,
            'priority_actions': [
                {
                    'priority': 1,
                    'action': 'Review confidence calculation',
                    'expected_impact': 'Reduce overconfident predictions'
                },
                {
                    'priority': 2,
                    'action': 'Analyze direction prediction logic',
                    'expected_impact': 'Improve accuracy in trending markets'
                },
                {
                    'priority': 3,
                    'action': 'Adjust indicator parameters',
                    'expected_impact': 'Better entry/exit timing'
                },
            ],
            'generated_at': datetime.now().isoformat()
        }
        
        return roadmap
