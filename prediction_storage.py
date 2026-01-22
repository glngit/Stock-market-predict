"""
Prediction Storage and History Module
Stores, tracks, and validates predictions against actual market data.
"""

import json
import csv
import pandas as pd
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import yfinance as yf

logger = logging.getLogger(__name__)


class PredictionStorage:
    """Store and manage prediction history."""
    
    def __init__(self, storage_dir: str = "prediction_history"):
        """
        Initialize prediction storage.
        
        Args:
            storage_dir: Directory to store prediction files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        self.predictions_file = self.storage_dir / "predictions.jsonl"
        self.validation_file = self.storage_dir / "validations.csv"
        self.performance_file = self.storage_dir / "performance_metrics.json"
        
    def save_prediction(self, prediction: Dict) -> None:
        """
        Save a prediction to history.
        
        Args:
            prediction: Dictionary containing prediction details
        """
        # Ensure required fields
        required_fields = ['ticker', 'timestamp', 'prediction', 'price', 'confidence', 
                          'target1', 'target2', 'stop_loss', 'reasoning']
        
        prediction['id'] = f"{prediction['ticker']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        prediction['saved_at'] = datetime.now().isoformat()
        
        # Save as JSONL (one prediction per line)
        with open(self.predictions_file, 'a') as f:
            f.write(json.dumps(prediction) + '\n')
        
        logger.info(f"Saved prediction: {prediction['id']}")
        
    def get_recent_predictions(self, ticker: str, days: int = 30, 
                              limit: Optional[int] = None) -> List[Dict]:
        """
        Get recent predictions for a ticker.
        
        Args:
            ticker: Stock ticker
            days: Get predictions from last N days
            limit: Maximum number of predictions to return
            
        Returns:
            List of prediction dictionaries
        """
        predictions = []
        cutoff_date = datetime.now() - timedelta(days=days)
        
        if not self.predictions_file.exists():
            return predictions
        
        with open(self.predictions_file, 'r') as f:
            for line in f:
                try:
                    pred = json.loads(line)
                    if pred['ticker'] == ticker:
                        pred_date = datetime.fromisoformat(pred['saved_at'])
                        if pred_date >= cutoff_date:
                            predictions.append(pred)
                except json.JSONDecodeError:
                    continue
        
        # Sort by date descending
        predictions.sort(key=lambda x: x['saved_at'], reverse=True)
        
        if limit:
            predictions = predictions[:limit]
        
        return predictions
    
    def validate_prediction(self, prediction_id: str) -> Optional[Dict]:
        """
        Validate a prediction against actual market data.
        
        Args:
            prediction_id: Prediction ID to validate
            
        Returns:
            Validation result dictionary
        """
        # Get the prediction
        prediction = self._get_prediction_by_id(prediction_id)
        if not prediction:
            logger.warning(f"Prediction not found: {prediction_id}")
            return None
        
        # Get actual market data
        ticker = prediction['ticker']
        pred_date = datetime.fromisoformat(prediction['saved_at'])
        
        # Get current price
        data = yf.download(ticker, start=pred_date.date(), progress=False, 
                          period='10d', interval='1d')
        
        if data.empty:
            logger.warning(f"No market data found for {ticker}")
            return None
        
        actual_price = data['Close'].iloc[-1]
        entry_price = prediction['price']
        
        # Calculate if prediction was correct
        prediction_direction = prediction['prediction'].upper()  # 'BULLISH' or 'BEARISH'
        
        # Determine actual direction
        if actual_price > entry_price * 1.01:  # 1% gain threshold
            actual_direction = 'BULLISH'
            hit_target = self._check_target_hit(prediction, actual_price)
        elif actual_price < entry_price * 0.99:  # 1% loss threshold
            actual_direction = 'BEARISH'
            hit_stop = self._check_stop_hit(prediction, actual_price)
        else:
            actual_direction = 'NEUTRAL'
            hit_target = False
            hit_stop = False
        
        # Create validation record
        validation = {
            'prediction_id': prediction_id,
            'ticker': ticker,
            'prediction_date': prediction['saved_at'],
            'validation_date': datetime.now().isoformat(),
            'days_held': (datetime.now() - pred_date).days,
            'predicted_direction': prediction_direction,
            'predicted_price': entry_price,
            'predicted_target1': prediction['target1'],
            'predicted_target2': prediction['target2'],
            'predicted_stop': prediction['stop_loss'],
            'actual_price': actual_price,
            'price_change_percent': ((actual_price - entry_price) / entry_price) * 100,
            'was_correct': prediction_direction == actual_direction,
            'hit_target': hit_target,
            'hit_stop': hit_stop,
            'confidence': prediction['confidence'],
            'reasoning': prediction.get('reasoning', '')
        }
        
        # Save validation
        self._save_validation(validation)
        
        return validation
    
    def _check_target_hit(self, prediction: Dict, actual_price: float) -> bool:
        """Check if either target price was hit."""
        target1 = prediction.get('target1', 0)
        target2 = prediction.get('target2', 0)
        
        if prediction['prediction'].upper() == 'BULLISH':
            return actual_price >= target1 or actual_price >= target2
        else:  # BEARISH
            return actual_price <= target1 or actual_price <= target2
    
    def _check_stop_hit(self, prediction: Dict, actual_price: float) -> bool:
        """Check if stop loss was hit."""
        stop_loss = prediction.get('stop_loss', 0)
        
        if prediction['prediction'].upper() == 'BULLISH':
            return actual_price <= stop_loss
        else:  # BEARISH
            return actual_price >= stop_loss
    
    def _get_prediction_by_id(self, prediction_id: str) -> Optional[Dict]:
        """Get a prediction by ID."""
        if not self.predictions_file.exists():
            return None
        
        with open(self.predictions_file, 'r') as f:
            for line in f:
                try:
                    pred = json.loads(line)
                    if pred['id'] == prediction_id:
                        return pred
                except json.JSONDecodeError:
                    continue
        
        return None
    
    def _save_validation(self, validation: Dict) -> None:
        """Save validation result to CSV."""
        file_exists = self.validation_file.exists()
        
        with open(self.validation_file, 'a', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=validation.keys())
            if not file_exists:
                writer.writeheader()
            writer.writerow(validation)
        
        logger.info(f"Saved validation: {validation['prediction_id']}")
    
    def get_performance_metrics(self, ticker: Optional[str] = None, 
                               days: int = 90) -> Dict:
        """
        Calculate performance metrics from validations.
        
        Args:
            ticker: Filter by ticker (None = all tickers)
            days: Analyze last N days
            
        Returns:
            Performance metrics dictionary
        """
        if not self.validation_file.exists():
            return {}
        
        df = pd.read_csv(self.validation_file)
        
        # Filter by date
        cutoff_date = datetime.now() - timedelta(days=days)
        df['validation_date'] = pd.to_datetime(df['validation_date'])
        df = df[df['validation_date'] >= cutoff_date]
        
        if ticker:
            df = df[df['ticker'] == ticker]
        
        if df.empty:
            return {}
        
        # Calculate metrics
        total_predictions = len(df)
        correct_predictions = (df['was_correct'] == True).sum()
        accuracy = (correct_predictions / total_predictions * 100) if total_predictions > 0 else 0
        
        bullish_preds = (df['predicted_direction'] == 'BULLISH').sum()
        bullish_correct = ((df['predicted_direction'] == 'BULLISH') & 
                          (df['was_correct'] == True)).sum()
        
        bearish_preds = (df['predicted_direction'] == 'BEARISH').sum()
        bearish_correct = ((df['predicted_direction'] == 'BEARISH') & 
                          (df['was_correct'] == True)).sum()
        
        # Profit/loss analysis
        avg_return = df['price_change_percent'].mean()
        max_gain = df['price_change_percent'].max()
        max_loss = df['price_change_percent'].min()
        
        metrics = {
            'total_predictions': total_predictions,
            'correct_predictions': correct_predictions,
            'accuracy_percent': round(accuracy, 2),
            'bullish_accuracy': round(bullish_correct / bullish_preds * 100, 2) if bullish_preds > 0 else 0,
            'bearish_accuracy': round(bearish_correct / bearish_preds * 100, 2) if bearish_preds > 0 else 0,
            'target_hit_rate': round((df['hit_target'] == True).sum() / total_predictions * 100, 2),
            'stop_hit_rate': round((df['hit_stop'] == True).sum() / total_predictions * 100, 2),
            'avg_return_percent': round(avg_return, 2),
            'max_gain_percent': round(max_gain, 2),
            'max_loss_percent': round(max_loss, 2),
            'avg_confidence': round(df['confidence'].mean(), 2),
            'period_days': days
        }
        
        return metrics
    
    def save_performance_metrics(self, metrics: Dict) -> None:
        """Save performance metrics to file."""
        metrics['saved_at'] = datetime.now().isoformat()
        
        history = []
        if self.performance_file.exists():
            with open(self.performance_file, 'r') as f:
                history = json.load(f)
        
        history.append(metrics)
        
        with open(self.performance_file, 'w') as f:
            json.dump(history, f, indent=2)
    
    def validate_all_predictions(self, ticker: Optional[str] = None) -> List[Dict]:
        """
        Validate all pending predictions.
        
        Args:
            ticker: Validate only for specific ticker
            
        Returns:
            List of validation results
        """
        predictions = self.get_recent_predictions(
            ticker if ticker else 'ALL',
            days=90
        )
        
        validations = []
        for pred in predictions:
            validation = self.validate_prediction(pred['id'])
            if validation:
                validations.append(validation)
        
        return validations
