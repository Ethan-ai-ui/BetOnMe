"""
Machine learning models for match outcome prediction
Includes Logistic Regression, XGBoost, and Poisson models
"""
import numpy as np
import pandas as pd
import logging
from typing import Dict, Tuple, Optional
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from xgboost import XGBClassifier
from scipy.stats import poisson
import joblib

logger = logging.getLogger(__name__)


class BaseModel:
    """Base class for prediction models"""
    
    def __init__(self, name: str):
        self.name = name
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.is_trained = False
    
    def fit(self, X: pd.DataFrame, y: pd.Series):
        """Fit model to training data"""
        raise NotImplementedError
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict class labels"""
        raise NotImplementedError
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict class probabilities"""
        raise NotImplementedError
    
    def save(self, path: str):
        """Save model to file"""
        joblib.dump(self, path)
        logger.info(f"Model saved to {path}")
    
    @staticmethod
    def load(path: str):
        """Load model from file"""
        model = joblib.load(path)
        logger.info(f"Model loaded from {path}")
        return model


class LogisticRegressionModel(BaseModel):
    """Logistic Regression for match outcome prediction"""
    
    def __init__(self):
        super().__init__("Logistic Regression")
        self.model = LogisticRegression(
            max_iter=1000,
            random_state=42,
            multi_class='multinomial',
            solver='lbfgs'
        )
        self.scaler = StandardScaler()
    
    def fit(self, X: pd.DataFrame, y: pd.Series, validation_split: float = 0.2):
        """
        Fit logistic regression model
        
        Args:
            X: Feature matrix
            y: Target labels (0=away win, 1=draw, 2=home win)
            validation_split: Fraction of data to use for validation
        """
        self.feature_names = X.columns.tolist()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        self.is_trained = True
        
        # Evaluate on training data
        train_score = self.model.score(X_scaled, y)
        logger.info(f"{self.name} training accuracy: {train_score:.4f}")
        
        return self
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict match outcomes"""
        if not self.is_trained:
            raise ValueError(f"{self.name} model not trained yet")
        
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict match outcome probabilities"""
        if not self.is_trained:
            raise ValueError(f"{self.name} model not trained yet")
        
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)


class XGBoostModel(BaseModel):
    """XGBoost model for match outcome prediction"""
    
    def __init__(self, params: Optional[Dict] = None):
        super().__init__("XGBoost")
        
        default_params = {
            "n_estimators": 100,
            "max_depth": 5,
            "learning_rate": 0.1,
            "random_state": 42,
            "objective": "multi:softprob",
            "num_class": 3,
        }
        
        if params:
            default_params.update(params)
        
        self.model = XGBClassifier(**default_params)
    
    def fit(self, X: pd.DataFrame, y: pd.Series, validation_split: float = 0.2):
        """
        Fit XGBoost model
        
        Args:
            X: Feature matrix
            y: Target labels (0=away win, 1=draw, 2=home win)
            validation_split: Fraction of data to use for validation
        """
        self.feature_names = X.columns.tolist()
        
        # Split into train/validation
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=validation_split, random_state=42
        )
        
        # Train with early stopping
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            early_stopping_rounds=10,
            verbose=False
        )
        
        self.is_trained = True
        
        # Evaluate
        train_score = self.model.score(X_train, y_train)
        val_score = self.model.score(X_val, y_val)
        logger.info(f"{self.name} train accuracy: {train_score:.4f}, val accuracy: {val_score:.4f}")
        
        return self
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict match outcomes"""
        if not self.is_trained:
            raise ValueError(f"{self.name} model not trained yet")
        
        return self.model.predict(X)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict match outcome probabilities"""
        if not self.is_trained:
            raise ValueError(f"{self.name} model not trained yet")
        
        return self.model.predict_proba(X)
    
    def get_feature_importance(self, top_n: int = 10) -> Dict[str, float]:
        """Get top N most important features"""
        if not self.is_trained:
            return {}
        
        importance = self.model.feature_importances_
        feature_importance = dict(zip(self.feature_names, importance))
        
        # Sort and get top N
        top_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        return dict(top_features)


class PoissonModel(BaseModel):
    """
    Poisson regression model for match outcome prediction
    Models expected goals and calculates match outcome probabilities
    """
    
    def __init__(self):
        super().__init__("Poisson")
        self.home_lr = LogisticRegression(max_iter=1000, random_state=42)
        self.away_lr = LogisticRegression(max_iter=1000, random_state=42)
        self.scaler = StandardScaler()
    
    def fit(self, X: pd.DataFrame, y: pd.Series):
        """
        Fit Poisson model
        
        Args:
            X: Feature matrix with xG-related features
            y: Target labels (0=away win, 1=draw, 2=home win)
        """
        self.feature_names = X.columns.tolist()
        
        # Select xG-related features
        xg_features = [col for col in X.columns if 'xg' in col.lower()]
        
        if not xg_features:
            logger.warning("No xG features found, using all features")
            X_xg = X
        else:
            X_xg = X[xg_features]
        
        X_scaled = self.scaler.fit_transform(X_xg)
        
        # Train separate models for home and away goals
        self.home_lr.fit(X_scaled, y)
        self.away_lr.fit(X_scaled, y)
        
        self.is_trained = True
        logger.info(f"{self.name} model trained")
        
        return self
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict match outcomes using Poisson"""
        if not self.is_trained:
            raise ValueError(f"{self.name} model not trained yet")
        
        proba = self.predict_proba(X)
        return np.argmax(proba, axis=1)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Calculate match outcome probabilities using Poisson distribution
        
        Assumption: Goal counts follow Poisson distribution with lambda = expected goals
        """
        if not self.is_trained:
            raise ValueError(f"{self.name} model not trained yet")
        
        # Extract xG features
        xg_features = [col for col in X.columns if 'xg' in col.lower()]
        
        if not xg_features:
            X_xg = X
        else:
            X_xg = X[xg_features]
        
        X_scaled = self.scaler.transform(X_xg)
        
        # Predict expected goals
        home_goals_pred = self.home_lr.predict(X_scaled)
        away_goals_pred = self.away_lr.predict(X_scaled)
        
        # Clamp to reasonable range (0-5 goals)
        home_goals_pred = np.clip(home_goals_pred + 1.5, 0, 5)  # Average ~1.5 goals
        away_goals_pred = np.clip(away_goals_pred + 1.2, 0, 5)  # Average ~1.2 goals
        
        # Calculate probabilities using Poisson
        proba = np.zeros((len(X), 3))
        
        for i in range(len(X)):
            home_lambda = home_goals_pred[i]
            away_lambda = away_goals_pred[i]
            
            # Calculate probability for each possible scoreline
            for home_goals in range(0, 6):
                for away_goals in range(0, 6):
                    p_home = poisson.pmf(home_goals, home_lambda)
                    p_away = poisson.pmf(away_goals, away_lambda)
                    
                    outcome_prob = p_home * p_away
                    
                    if home_goals > away_goals:
                        proba[i, 2] += outcome_prob  # Home win
                    elif home_goals == away_goals:
                        proba[i, 1] += outcome_prob  # Draw
                    else:
                        proba[i, 0] += outcome_prob  # Away win
            
            # Normalize probabilities
            proba[i] = proba[i] / np.sum(proba[i])
        
        return proba


class EnsembleModel(BaseModel):
    """Ensemble model combining multiple models"""
    
    def __init__(self, models: list):
        super().__init__("Ensemble")
        self.models = models
    
    def fit(self, X: pd.DataFrame, y: pd.Series):
        """Fit all models"""
        for model in self.models:
            model.fit(X, y)
        
        self.is_trained = True
        return self
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict using majority voting"""
        predictions = np.array([model.predict(X) for model in self.models])
        # Majority voting
        return np.apply_along_axis(lambda x: np.bincount(x).argmax(), axis=0, arr=predictions)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Average probabilities across models"""
        probas = np.array([model.predict_proba(X) for model in self.models])
        return np.mean(probas, axis=0)


class ModelTrainer:
    """Train and evaluate models"""
    
    @staticmethod
    def train_models(X_train: pd.DataFrame, y_train: pd.Series, 
                    X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, BaseModel]:
        """
        Train all available models
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_test: Test features
            y_test: Test labels
        
        Returns:
            Dictionary of trained models
        """
        models = {}
        
        # Train Logistic Regression
        logger.info("Training Logistic Regression...")
        lr_model = LogisticRegressionModel()
        lr_model.fit(X_train, y_train)
        lr_score = lr_model.model.score(lr_model.scaler.transform(X_test), y_test)
        logger.info(f"Logistic Regression test accuracy: {lr_score:.4f}")
        models["logistic_regression"] = lr_model
        
        # Train XGBoost
        logger.info("Training XGBoost...")
        xgb_model = XGBoostModel()
        xgb_model.fit(X_train, y_train)
        xgb_score = xgb_model.model.score(X_test, y_test)
        logger.info(f"XGBoost test accuracy: {xgb_score:.4f}")
        models["xgboost"] = xgb_model
        
        # Train Poisson
        logger.info("Training Poisson...")
        poisson_model = PoissonModel()
        poisson_model.fit(X_train, y_train)
        poisson_preds = poisson_model.predict(X_test)
        poisson_score = np.mean(poisson_preds == y_test)
        logger.info(f"Poisson test accuracy: {poisson_score:.4f}")
        models["poisson"] = poisson_model
        
        return models


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    from src.features.engineer import FeatureEngineer
    
    print("Models module loaded successfully")
