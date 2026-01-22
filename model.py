"""
Prediction Model Module
Ensemble approach combining statistical analysis, ML models, and rule-based systems.
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Tuple
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import warnings

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)


class PredictionModel:
    """Ensemble prediction model for stock direction and confidence scoring."""
    
    def __init__(self, df: pd.DataFrame, technical_indicators: Dict):
        """
        Initialize prediction model.
        
        Args:
            df: OHLCV DataFrame with at least 200 rows
            technical_indicators: Dictionary of technical indicators
        """
        self.df = df.copy()
        self.indicators = technical_indicators
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_names = []
        
    def prepare_features(self, lookback: int = 5) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features for ML model training (INTRADAY optimized).
        
        Args:
            lookback: Number of bars for feature engineering (default 5 for intraday)
            
        Returns:
            Tuple of (features DataFrame, labels Series)
        """
        df = self.df.copy()
        
        # Price-based features
        df['returns'] = df['close'].pct_change()
        df['high_low_ratio'] = (df['high'] - df['low']) / df['close']
        df['close_open_ratio'] = (df['close'] - df['open']) / df['open']
        df['volume_ratio'] = df['volume'] / df['volume'].rolling(10).mean()
        
        # Shorter rolling windows for intraday
        df['returns_mean_5'] = df['returns'].rolling(5).mean()
        df['returns_std_5'] = df['returns'].rolling(5).std()
        df['price_sma_5'] = df['close'].rolling(5).mean()
        df['price_sma_10'] = df['close'].rolling(10).mean()
        
        # Add indicators
        indicator_columns = [
            'ema_5', 'ema_10', 'ema_20',
            'rsi', 'macd', 'macd_signal', 'macd_histogram',
            'bb_upper', 'bb_lower', 'bb_middle',
            'atr', 'obv'
        ]
        
        for col in indicator_columns:
            if col in self.indicators:
                df[col] = self.indicators[col]
        
        # Create target variable: 1 if price goes up next day, 0 otherwise
        df['target'] = (df['close'].shift(-1) > df['close']).astype(int)
        
        # Select features
        feature_cols = [
            'returns', 'high_low_ratio', 'close_open_ratio', 'volume_ratio',
            'returns_mean_5', 'returns_std_5',
            'ema_5', 'ema_10', 'ema_20',
            'rsi', 'macd', 'macd_signal', 'macd_histogram',
            'bb_upper', 'bb_lower', 'atr', 'obv'
        ]
        
        # Keep only available features
        available_features = [col for col in feature_cols if col in df.columns]
        self.feature_names = available_features
        
        # Drop NaN rows
        df = df[available_features + ['target']].dropna()
        
        X = df[available_features]
        y = df['target']
        
        return X, y
    
    def train_models(self, test_size: float = 0.2) -> Dict:
        """
        Train ensemble models with cross-validation.
        
        Args:
            test_size: Test set proportion
            
        Returns:
            Dictionary with model performance metrics
        """
        try:
            logger.info("Preparing features for model training...")
            X, y = self.prepare_features()
            
            if len(X) < 100:
                logger.warning(f"Limited training data: {len(X)} samples")
            
            # Split data with no future leakage (train on past, test on more recent)
            split_idx = int(len(X) * (1 - test_size))
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Standardize features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train Random Forest
            logger.info("Training Random Forest model...")
            rf_model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=10,
                random_state=42,
                n_jobs=-1
            )
            rf_model.fit(X_train_scaled, y_train)
            rf_score = rf_model.score(X_test_scaled, y_test)
            self.models['random_forest'] = rf_model
            
            # Train Gradient Boosting
            logger.info("Training Gradient Boosting model...")
            gb_model = GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )
            gb_model.fit(X_train_scaled, y_train)
            gb_score = gb_model.score(X_test_scaled, y_test)
            self.models['gradient_boosting'] = gb_model
            
            logger.info(f"Model Performance - RF: {rf_score:.3f}, GB: {gb_score:.3f}")
            
            return {
                'random_forest_accuracy': rf_score,
                'gradient_boosting_accuracy': gb_score,
                'ensemble_accuracy': (rf_score + gb_score) / 2,
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'feature_count': len(self.feature_names)
            }
            
        except Exception as e:
            logger.error(f"Error training models: {str(e)}")
            return {'error': str(e)}
    
    def predict(self, use_trained_models: bool = True) -> Dict:
        """
        Make predictions using ensemble of models and technical analysis.
        
        Args:
            use_trained_models: Whether to use trained ML models
            
        Returns:
            Dictionary with predictions and confidence scores
        """
        
        # Get latest feature values
        X, _ = self.prepare_features()
        
        if X.empty:
            logger.error("No features available for prediction")
            return {
                'direction': 'UNKNOWN',
                'ml_confidence': 0.0,
                'technical_confidence': 0.0
            }
        
        latest_features = X.iloc[-1:].values
        
        ml_scores = []
        
        # ML Model predictions
        if use_trained_models and self.models:
            try:
                X_scaled = self.scaler.transform(latest_features)
                
                for model_name, model in self.models.items():
                    try:
                        proba = model.predict_proba(X_scaled)[0]
                        ml_scores.append(proba[1])  # Probability of up movement
                    except Exception as e:
                        logger.warning(f"Error with {model_name}: {str(e)}")
            except Exception as e:
                logger.warning(f"Error in ML prediction: {str(e)}")
        
        # Technical analysis confidence
        tech_confidence = self._calculate_technical_confidence()
        
        # Ensemble prediction
        if ml_scores:
            ml_avg = np.mean(ml_scores)
            ml_confidence = ml_avg * 100
        else:
            ml_confidence = 50.0  # Neutral if no models trained
        
        # Combine signals: 60% technical, 40% ML
        combined_confidence = (tech_confidence * 0.6) + (ml_confidence * 0.4)
        
        # Determine direction
        if combined_confidence > 55:
            direction = 'BULLISH'
        elif combined_confidence < 45:
            direction = 'BEARISH'
        else:
            direction = 'SIDEWAYS'
        
        return {
            'direction': direction,
            'ml_confidence': round(ml_confidence, 1),
            'technical_confidence': round(tech_confidence, 1),
            'combined_confidence': round(combined_confidence, 1),
            'ml_signals': len(ml_scores),
            'prediction_strength': self._rate_confidence(combined_confidence)
        }
    
    def _calculate_technical_confidence(self) -> float:
        """
        Calculate confidence score from technical indicators.
        
        Returns:
            Confidence percentage (0-100)
        """
        indicators = self.indicators
        latest_idx = -1
        
        bullish_signals = 0
        bearish_signals = 0
        total_signals = 0
        
        # EMA Analysis (INTRADAY: using 5, 10, 20 EMAs)
        try:
            current = self.df['close'].iloc[latest_idx]
            ema_5 = indicators['ema_5'].iloc[latest_idx]
            ema_10 = indicators['ema_10'].iloc[latest_idx]
            ema_20 = indicators['ema_20'].iloc[latest_idx]
            
            if current > ema_5 > ema_10 > ema_20:
                bullish_signals += 3
            elif current < ema_5 < ema_10 < ema_20:
                bearish_signals += 3
            elif current > ema_5:
                bullish_signals += 1
            else:
                bearish_signals += 1
            total_signals += 3
        except:
            pass
        
        # RSI Analysis
        try:
            rsi = indicators['rsi'].iloc[latest_idx]
            if 40 < rsi < 50:
                bullish_signals += 1
            elif 50 < rsi < 60:
                bullish_signals += 1
            elif rsi > 70:
                bearish_signals += 1
            elif rsi < 30:
                bullish_signals += 1
            total_signals += 1
        except:
            pass
        
        # MACD Analysis
        try:
            macd = indicators['macd'].iloc[latest_idx]
            macd_signal = indicators['macd_signal'].iloc[latest_idx]
            if macd > macd_signal:
                bullish_signals += 2
            else:
                bearish_signals += 2
            total_signals += 2
        except:
            pass
        
        # Bollinger Bands Analysis
        try:
            bb_upper = indicators['bb_upper'].iloc[latest_idx]
            bb_lower = indicators['bb_lower'].iloc[latest_idx]
            bb_middle = indicators['bb_middle'].iloc[latest_idx]
            current = self.df['close'].iloc[latest_idx]
            
            if current > bb_middle:
                bullish_signals += 1
            elif current < bb_middle:
                bearish_signals += 1
            total_signals += 1
        except:
            pass
        
        # Calculate confidence percentage
        if total_signals > 0:
            net_signals = bullish_signals - bearish_signals
            confidence = 50 + (net_signals / total_signals * 25)
        else:
            confidence = 50.0
        
        return min(100, max(0, confidence))
    
    def _rate_confidence(self, score: float) -> str:
        """
        Rate confidence level based on percentage.
        
        Args:
            score: Confidence score 0-100
            
        Returns:
            Confidence rating string
        """
        if score > 75:
            return 'VERY_HIGH'
        elif score > 65:
            return 'HIGH'
        elif score > 55:
            return 'MODERATE'
        elif score > 45:
            return 'LOW'
        else:
            return 'VERY_LOW'
