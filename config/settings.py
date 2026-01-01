"""
Configuration settings for BetOnMe
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
PREDICTIONS_DIR = DATA_DIR / "predictions"
MODELS_DIR = BASE_DIR / "models"
LOGS_DIR = BASE_DIR / "logs"

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./betonme.db")

# API Keys and Credentials
FOOTBALL_DATA_API_KEY = os.getenv("FOOTBALL_DATA_API_KEY", "")
BETFAIR_USERNAME = os.getenv("BETFAIR_USERNAME", "")
BETFAIR_PASSWORD = os.getenv("BETFAIR_PASSWORD", "")

# Model Configuration
TRAIN_TEST_SPLIT = 0.8
RANDOM_STATE = 42
CROSS_VALIDATION_FOLDS = 5

# Backtesting Configuration
INITIAL_BANKROLL = 1000  # Starting amount in currency units
MIN_BET_SIZE = 10
MAX_BET_SIZE = 100
MIN_EV_THRESHOLD = 0.05  # Minimum 5% expected value to place bet

# Odds Configuration
BOOKMAKERS = [
    "betfair",
    "pinnacle",
    "bet365",
    "william_hill"
]

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Feature Engineering
FORM_WINDOW = 6  # Last N matches for form calculation
XG_WINDOW = 5    # Last N matches for xG averaging

# Machine Learning
MODEL_TYPES = {
    "logistic_regression": {
        "enabled": True,
        "params": {}
    },
    "xgboost": {
        "enabled": True,
        "params": {
            "n_estimators": 100,
            "max_depth": 5,
            "learning_rate": 0.1,
            "random_state": RANDOM_STATE
        }
    },
    "poisson": {
        "enabled": True,
        "params": {}
    }
}

# Probability thresholds for recommendations
HIGH_CONFIDENCE_THRESHOLD = 0.70  # Show as strong recommendation
MEDIUM_CONFIDENCE_THRESHOLD = 0.55  # Show as moderate recommendation
