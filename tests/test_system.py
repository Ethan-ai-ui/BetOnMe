"""
Unit tests for BetOnMe system
"""
import pytest
import pandas as pd
import numpy as np
from src.features.engineer import FeatureEngineer
from src.models.predictor import LogisticRegressionModel, XGBoostModel, PoissonModel
from src.odds.processor import OddsConverter, OddsComparator
from src.betting.strategy import BettingStrategy
from src.backtesting.backtest import Backtester


class TestFeatureEngineer:
    """Test feature engineering"""
    
    def setup_method(self):
        self.engineer = FeatureEngineer()
        self.sample_matches = [
            {
                "home_team": "Arsenal",
                "away_team": "Chelsea",
                "home_goals": 2,
                "away_goals": 1,
                "home_xg": 1.5,
                "away_xg": 0.8,
            },
            {
                "home_team": "Man United",
                "away_team": "Arsenal",
                "home_goals": 1,
                "away_goals": 1,
                "home_xg": 1.2,
                "away_xg": 1.3,
            },
            {
                "home_team": "Arsenal",
                "away_team": "Liverpool",
                "home_goals": 3,
                "away_goals": 0,
                "home_xg": 2.1,
                "away_xg": 0.5,
            },
        ]
    
    def test_calculate_team_form(self):
        """Test team form calculation"""
        form = self.engineer.calculate_team_form("Arsenal", self.sample_matches, window=3)
        
        assert form["wins"] == 2
        assert form["draws"] == 0
        assert form["losses"] == 0
        assert form["goals_for"] == 6
        assert form["goals_against"] == 2
    
    def test_calculate_xg_stats(self):
        """Test xG statistics"""
        xg = self.engineer.calculate_xg_stats("Arsenal", self.sample_matches, window=3)
        
        assert xg["avg_xg_for"] > 0
        assert xg["avg_xg_against"] > 0
    
    def test_create_match_features(self):
        """Test feature creation for a match"""
        features = self.engineer.create_match_features("Arsenal", "Liverpool", self.sample_matches)
        
        assert "home_wins" in features
        assert "away_wins" in features
        assert "form_difference" in features


class TestOddsConverter:
    """Test odds conversion"""
    
    def test_decimal_to_probability(self):
        """Test decimal odds to probability conversion"""
        prob = OddsConverter.decimal_to_probability(2.0)
        assert prob == 0.5
        
        prob = OddsConverter.decimal_to_probability(2.5)
        assert abs(prob - 0.4) < 0.01
    
    def test_probability_to_decimal(self):
        """Test probability to decimal odds conversion"""
        odds = OddsConverter.probability_to_decimal(0.5)
        assert odds == 2.0
        
        odds = OddsConverter.probability_to_decimal(0.4)
        assert abs(odds - 2.5) < 0.01
    
    def test_normalize_probabilities(self):
        """Test probability normalization"""
        probs = {"home": 0.55, "draw": 0.35, "away": 0.15}
        normalized = OddsConverter.normalize_probabilities(probs)
        
        total = sum(normalized.values())
        assert abs(total - 1.0) < 0.001


class TestOddsComparator:
    """Test odds comparison and value detection"""
    
    def test_calculate_expected_value(self):
        """Test expected value calculation"""
        ev = OddsComparator.calculate_expected_value(stake=100, odds=2.0, probability=0.6)
        # EV = (0.6 * 2.0 - 1) * 100 = 0.2 * 100 = 20
        assert abs(ev - 20) < 0.01


class TestBettingStrategy:
    """Test betting strategy"""
    
    def setup_method(self):
        self.strategy = BettingStrategy(bankroll=1000, min_ev=0.05)
    
    def test_place_bet(self):
        """Test placing a bet"""
        bet = self.strategy.place_bet(
            match_id="match_1",
            outcome="home_win",
            model_prob=0.60,
            bookmaker_prob=0.50,
            odds=2.0
        )
        
        assert bet is not None
        assert bet["outcome"] == "home_win"
        assert bet["stake"] > 0
    
    def test_settle_bet_win(self):
        """Test settling a winning bet"""
        self.strategy.place_bet(
            match_id="match_1",
            outcome="home_win",
            model_prob=0.60,
            bookmaker_prob=0.50,
            odds=2.0
        )
        
        profit = self.strategy.settle_bet("match_1", "home_win")
        assert profit > 0
    
    def test_settle_bet_loss(self):
        """Test settling a losing bet"""
        self.strategy.place_bet(
            match_id="match_1",
            outcome="home_win",
            model_prob=0.60,
            bookmaker_prob=0.50,
            odds=2.0
        )
        
        profit = self.strategy.settle_bet("match_1", "away_win")
        assert profit < 0


class TestModels:
    """Test prediction models"""
    
    def setup_method(self):
        # Create sample data
        np.random.seed(42)
        self.X_train = pd.DataFrame(np.random.randn(100, 10))
        self.y_train = pd.Series(np.random.randint(0, 3, 100))
        self.X_test = pd.DataFrame(np.random.randn(20, 10))
    
    def test_logistic_regression(self):
        """Test logistic regression model"""
        model = LogisticRegressionModel()
        model.fit(self.X_train, self.y_train)
        
        proba = model.predict_proba(self.X_test)
        assert proba.shape == (20, 3)
        assert np.allclose(proba.sum(axis=1), 1)
    
    def test_xgboost(self):
        """Test XGBoost model"""
        model = XGBoostModel()
        model.fit(self.X_train, self.y_train)
        
        proba = model.predict_proba(self.X_test)
        assert proba.shape == (20, 3)
        assert np.allclose(proba.sum(axis=1), 1)
    
    def test_poisson(self):
        """Test Poisson model"""
        model = PoissonModel()
        model.fit(self.X_train, self.y_train)
        
        proba = model.predict_proba(self.X_test)
        assert proba.shape == (20, 3)
        assert np.allclose(proba.sum(axis=1), 1)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
