"""
Prediction Tracking Integration Module
Integrates prediction storage and analysis into the main prediction system.
"""

import logging
from datetime import datetime
from typing import Dict, Optional
from prediction_storage import PredictionStorage
from prediction_analyzer import PredictionAnalyzer

logger = logging.getLogger(__name__)


class PredictionTracker:
    """Track and manage predictions with automatic storage and validation."""
    
    def __init__(self, storage_dir: str = "prediction_history"):
        """
        Initialize tracker.
        
        Args:
            storage_dir: Directory for storing predictions
        """
        self.storage = PredictionStorage(storage_dir)
        self.analyzer = PredictionAnalyzer(storage_dir)
    
    def record_prediction(self, ticker: str, prediction: str, current_price: float,
                         target1: float, target2: float, stop_loss: float,
                         confidence: float, reasoning: str = "") -> Dict:
        """
        Record a new prediction.
        
        Args:
            ticker: Stock ticker
            prediction: 'BULLISH' or 'BEARISH'
            current_price: Entry price
            target1: First target price
            target2: Second target price
            stop_loss: Stop loss price
            confidence: Confidence score (0-100)
            reasoning: Explanation for the prediction
            
        Returns:
            Recorded prediction record
        """
        prediction_record = {
            'ticker': ticker,
            'timestamp': datetime.now().isoformat(),
            'prediction': prediction.upper(),
            'price': current_price,
            'target1': target1,
            'target2': target2,
            'stop_loss': stop_loss,
            'confidence': confidence,
            'reasoning': reasoning,
        }
        
        self.storage.save_prediction(prediction_record)
        logger.info(f"Recorded prediction: {ticker} {prediction}")
        
        return prediction_record
    
    def check_previous_predictions(self, ticker: str, days: int = 30) -> Dict:
        """
        Check previous predictions for a ticker and their performance.
        
        Args:
            ticker: Stock ticker
            days: Check predictions from last N days
            
        Returns:
            Performance report with validation results
        """
        predictions = self.storage.get_recent_predictions(ticker, days)
        
        if not predictions:
            return {
                'ticker': ticker,
                'message': f'No predictions found for {ticker} in last {days} days',
                'previous_predictions': []
            }
        
        report = {
            'ticker': ticker,
            'total_predictions': len(predictions),
            'previous_predictions': predictions,
            'validations': [],
            'performance_summary': {},
        }
        
        # Validate each prediction
        for pred in predictions:
            validation = self.storage.validate_prediction(pred['id'])
            if validation:
                report['validations'].append(validation)
        
        # Get performance metrics
        metrics = self.storage.get_performance_metrics(ticker, days)
        report['performance_summary'] = metrics
        
        return report
    
    def analyze_failed_predictions(self, ticker: Optional[str] = None) -> Dict:
        """
        Analyze why predictions have failed.
        
        Args:
            ticker: Analyze specific ticker or all
            
        Returns:
            Analysis report with recommendations
        """
        analysis = self.analyzer.analyze_failed_predictions(ticker)
        return analysis
    
    def get_improvement_suggestions(self, ticker: Optional[str] = None) -> Dict:
        """
        Get specific improvement suggestions for the model.
        
        Args:
            ticker: Get suggestions for specific ticker
            
        Returns:
            Improvement suggestions with priority
        """
        # Check failed predictions
        analysis = self.analyzer.analyze_failed_predictions(ticker)
        
        # Get high-impact improvements
        high_impact = self.analyzer.identify_high_value_improvements()
        
        suggestions = {
            'generated_at': datetime.now().isoformat(),
            'ticker': ticker or 'ALL',
            'recent_failures': analysis,
            'high_impact_opportunities': high_impact,
            'model_improvements': self._get_model_improvements(analysis),
        }
        
        return suggestions
    
    def _get_model_improvements(self, analysis: Dict) -> list:
        """Extract model improvement recommendations from analysis."""
        recommendations = analysis.get('recommendations', [])
        return recommendations
    
    def generate_performance_dashboard(self, ticker: Optional[str] = None,
                                      days: int = 90) -> Dict:
        """
        Generate comprehensive performance dashboard.
        
        Args:
            ticker: Specific ticker or all
            days: Analysis period
            
        Returns:
            Dashboard data
        """
        metrics = self.storage.get_performance_metrics(ticker, days)
        analysis = self.analyzer.analyze_failed_predictions(ticker, days)
        
        dashboard = {
            'period': f'Last {days} days',
            'generated_at': datetime.now().isoformat(),
            'overall_metrics': metrics,
            'failure_analysis': analysis,
            'next_steps': self._get_next_steps(metrics, analysis),
        }
        
        return dashboard
    
    def _get_next_steps(self, metrics: Dict, analysis: Dict) -> list:
        """Determine next steps based on performance."""
        steps = []
        
        if metrics.get('accuracy_percent', 0) < 50:
            steps.append({
                'priority': 'CRITICAL',
                'action': 'Model accuracy below 50% - review entire prediction logic',
                'impact': 'High risk of losses'
            })
        elif metrics.get('accuracy_percent', 0) < 60:
            steps.append({
                'priority': 'HIGH',
                'action': 'Model accuracy below 60% - analyze recent failures',
                'impact': 'More losses than gains'
            })
        else:
            steps.append({
                'priority': 'MEDIUM',
                'action': 'Continue monitoring and collect more data',
                'impact': 'Model performing reasonably'
            })
        
        recommendations = analysis.get('recommendations', [])
        for i, rec in enumerate(recommendations[:3], 1):  # Top 3
            steps.append({
                'priority': 'MEDIUM',
                'action': rec,
                'impact': 'Potential accuracy improvement'
            })
        
        return steps
    
    def print_performance_report(self, ticker: Optional[str] = None) -> None:
        """Print a formatted performance report."""
        dashboard = self.generate_performance_dashboard(ticker)
        
        print("\n" + "="*70)
        print("PREDICTION PERFORMANCE REPORT")
        print("="*70)
        print(f"Period: {dashboard['period']}")
        print(f"Generated: {dashboard['generated_at']}\n")
        
        # Overall Metrics
        metrics = dashboard['overall_metrics']
        if metrics:
            print("📊 OVERALL METRICS")
            print("-" * 70)
            print(f"  Total Predictions: {metrics.get('total_predictions', 0)}")
            print(f"  Correct Predictions: {metrics.get('correct_predictions', 0)}")
            print(f"  Accuracy: {metrics.get('accuracy_percent', 0)}%")
            print(f"  Bullish Accuracy: {metrics.get('bullish_accuracy', 0)}%")
            print(f"  Bearish Accuracy: {metrics.get('bearish_accuracy', 0)}%")
            print(f"  Target Hit Rate: {metrics.get('target_hit_rate', 0)}%")
            print(f"  Average Return: {metrics.get('avg_return_percent', 0)}%")
            print(f"  Avg Confidence: {metrics.get('avg_confidence', 0)}\n")
        
        # Failure Analysis
        analysis = dashboard['failure_analysis']
        if analysis and 'failure_patterns' in analysis:
            print("❌ FAILURE ANALYSIS")
            print("-" * 70)
            patterns = analysis['failure_patterns']
            print(f"  Failed Bullish Predictions: {patterns.get('false_bullish', 0)}")
            print(f"  Failed Bearish Predictions: {patterns.get('false_bearish', 0)}")
            print(f"  Avg Loss on Failure: {patterns.get('avg_loss_on_failure', 0)}%")
            print(f"  Worst Case Loss: {patterns.get('worst_case_loss', 0)}%\n")
        
        # Recommendations
        print("💡 RECOMMENDATIONS")
        print("-" * 70)
        if analysis and 'recommendations' in analysis:
            for i, rec in enumerate(analysis['recommendations'], 1):
                print(f"  {i}. {rec}")
        
        # Next Steps
        print("\n📋 NEXT STEPS")
        print("-" * 70)
        for step in dashboard['next_steps'][:5]:
            print(f"  [{step['priority']}] {step['action']}")
            print(f"             Impact: {step['impact']}\n")
        
        print("="*70 + "\n")


# Global tracker instance
_tracker = None


def get_tracker(storage_dir: str = "prediction_history") -> PredictionTracker:
    """Get or create the global tracker instance."""
    global _tracker
    if _tracker is None:
        _tracker = PredictionTracker(storage_dir)
    return _tracker


def record_prediction(ticker: str, prediction: str, current_price: float,
                     target1: float, target2: float, stop_loss: float,
                     confidence: float, reasoning: str = "") -> Dict:
    """
    Convenience function to record a prediction.
    
    Args:
        Same as PredictionTracker.record_prediction
        
    Returns:
        Recorded prediction record
    """
    return get_tracker().record_prediction(
        ticker, prediction, current_price, target1, target2, 
        stop_loss, confidence, reasoning
    )


def check_previous_predictions(ticker: str, days: int = 30) -> Dict:
    """
    Convenience function to check previous predictions.
    
    Args:
        ticker: Stock ticker
        days: Check predictions from last N days
        
    Returns:
        Performance report
    """
    return get_tracker().check_previous_predictions(ticker, days)


def analyze_failed_predictions(ticker: Optional[str] = None) -> Dict:
    """Convenience function to analyze failed predictions."""
    return get_tracker().analyze_failed_predictions(ticker)


def print_performance_report(ticker: Optional[str] = None) -> None:
    """Convenience function to print performance report."""
    get_tracker().print_performance_report(ticker)
