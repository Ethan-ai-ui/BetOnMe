"""
Main entry point for BetOnMe system
"""
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import LOGS_DIR
from src.logging.tracker import setup_logging, PredictionTracker
from src.data_collection.collector import FootballDataCollector, MatchDataProcessor
from src.features.engineer import FeatureEngineer
from src.models.predictor import ModelTrainer, EnsembleModel, LogisticRegressionModel, XGBoostModel, PoissonModel
from src.odds.processor import OddsConverter, OddsMargin, OddsComparator
from src.betting.strategy import BettingStrategy, BetRanker
from src.backtesting.backtest import Backtester, BacktestAnalyzer
from src.database.models import init_db

# Setup logging
logger = setup_logging("main")
logger.info("BetOnMe system starting...")

# Create logs directory
LOGS_DIR.mkdir(exist_ok=True)

# Initialize database
init_db()
logger.info("Database initialized")


def setup_system():
    """Setup the betting system"""
    logger.info("Setting up BetOnMe system...")
    
    # Initialize components
    collector = FootballDataCollector()
    processor = MatchDataProcessor()
    engineer = FeatureEngineer()
    tracker = PredictionTracker()
    
    logger.info("System setup complete")
    
    return {
        "collector": collector,
        "processor": processor,
        "engineer": engineer,
        "tracker": tracker,
    }


def run_prediction_pipeline():
    """Run the prediction pipeline"""
    logger.info("Running prediction pipeline...")
    
    # Setup system
    system = setup_system()
    
    # Fetch data
    logger.info("Fetching match data...")
    collector = system["collector"]
    matches = collector.get_upcoming_matches(days_ahead=7)
    logger.info(f"Found {len(matches)} upcoming matches")
    
    # Get historical data for feature engineering
    logger.info("Fetching historical data...")
    historical_matches = collector.get_matches(season="2024")
    logger.info(f"Fetched {len(historical_matches)} historical matches")
    
    # Create features
    logger.info("Creating features...")
    engineer = system["engineer"]
    features_list = []
    
    for match in matches:
        home_team = match.get("home_team")
        away_team = match.get("away_team")
        
        features = engineer.create_match_features(home_team, away_team, historical_matches)
        features_list.append({
            "match_id": match.get("api_id"),
            "home_team": home_team,
            "away_team": away_team,
            "features": features
        })
    
    logger.info(f"Created features for {len(features_list)} matches")
    
    # TODO: Train models and make predictions
    
    return features_list


def run_backtest(season: str = "2023"):
    """Run backtesting on historical season"""
    logger.info(f"Running backtest on {season} season...")
    
    collector = FootballDataCollector()
    
    # Fetch historical matches
    matches = collector.get_matches(season=season)
    logger.info(f"Fetched {len(matches)} matches for {season} season")
    
    # TODO: Get predictions and odds
    # predictions = []
    # odds_data = []
    
    # backtester = Backtester(initial_bankroll=1000)
    # report = backtester.run_backtest(matches, predictions, odds_data)
    
    # logger.info(f"Backtest Report: {report}")


def main():
    """Main entry point"""
    logger.info("=" * 50)
    logger.info("BetOnMe - Premier League Betting Prediction System")
    logger.info("=" * 50)
    
    try:
        # Run prediction pipeline
        # run_prediction_pipeline()
        
        # Run backtest
        # run_backtest()
        
        logger.info("System running. Visit http://localhost:5000 to use the API")
        
        # Start Flask API
        from src.api.app import app
        app.run(host="0.0.0.0", port=5000, debug=True)
        
    except KeyboardInterrupt:
        logger.info("System shutdown requested")
    except Exception as e:
        logger.error(f"Error in main: {e}", exc_info=True)
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
