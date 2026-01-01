"""
Logging configuration and prediction tracking
"""
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from config.settings import LOGS_DIR, LOG_LEVEL

# Create logs directory
LOGS_DIR.mkdir(exist_ok=True)


class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)


def setup_logging(name: str = "betonme") -> logging.Logger:
    """
    Setup logging configuration
    
    Args:
        name: Logger name
    
    Returns:
        Configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(LOG_LEVEL)
    
    # File handler (JSON format)
    log_file = LOGS_DIR / f"{name}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(JSONFormatter())
    
    # Console handler (basic format)
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    console_handler.setFormatter(console_formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


class PredictionTracker:
    """Track predictions and outcomes"""
    
    def __init__(self, log_dir: Path = LOGS_DIR):
        self.log_dir = log_dir
        self.log_dir.mkdir(exist_ok=True)
        self.predictions_file = log_dir / "predictions.jsonl"
        self.logger = setup_logging("prediction_tracker")
    
    def log_prediction(self, match_id: str, home_team: str, away_team: str,
                      predictions: Dict, model_name: str = "ensemble"):
        """
        Log a model prediction
        
        Args:
            match_id: Match identifier
            home_team: Home team name
            away_team: Away team name
            predictions: Dictionary with probabilities
            model_name: Name of the model
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "match_id": match_id,
            "home_team": home_team,
            "away_team": away_team,
            "model": model_name,
            "home_win_prob": predictions.get("home_win_prob", 0),
            "draw_prob": predictions.get("draw_prob", 0),
            "away_win_prob": predictions.get("away_win_prob", 0),
            "confidence": predictions.get("confidence", 0),
            "type": "prediction"
        }
        
        with open(self.predictions_file, "a") as f:
            f.write(json.dumps(record) + "\n")
        
        self.logger.info(f"Prediction logged for {home_team} vs {away_team}")
    
    def log_outcome(self, match_id: str, home_team: str, away_team: str, 
                   result: str, home_goals: int, away_goals: int):
        """
        Log match outcome
        
        Args:
            match_id: Match identifier
            home_team: Home team name
            away_team: Away team name
            result: Match result (home_win, draw, away_win)
            home_goals: Goals scored by home team
            away_goals: Goals scored by away team
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "match_id": match_id,
            "home_team": home_team,
            "away_team": away_team,
            "result": result,
            "home_goals": home_goals,
            "away_goals": away_goals,
            "type": "outcome"
        }
        
        with open(self.predictions_file, "a") as f:
            f.write(json.dumps(record) + "\n")
        
        self.logger.info(f"Outcome logged: {home_team} {home_goals}-{away_goals} {away_team}")
    
    def log_bet(self, bet_id: str, match_id: str, outcome: str, stake: float,
               odds: float, expected_value: float, bookmaker: str):
        """
        Log a placed bet
        
        Args:
            bet_id: Bet identifier
            match_id: Match identifier
            outcome: Bet outcome (home_win, draw, away_win)
            stake: Bet amount
            odds: Decimal odds
            expected_value: Expected value calculation
            bookmaker: Bookmaker name
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "bet_id": bet_id,
            "match_id": match_id,
            "outcome": outcome,
            "stake": stake,
            "odds": odds,
            "expected_value": expected_value,
            "bookmaker": bookmaker,
            "type": "bet_placed"
        }
        
        with open(self.predictions_file, "a") as f:
            f.write(json.dumps(record) + "\n")
        
        self.logger.info(f"Bet placed: {outcome} on {match_id}, EV: {expected_value:.4f}")
    
    def log_settlement(self, bet_id: str, match_id: str, result: str, 
                      profit_loss: float):
        """
        Log bet settlement
        
        Args:
            bet_id: Bet identifier
            match_id: Match identifier
            result: Bet result (won, lost, void)
            profit_loss: Profit or loss amount
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "bet_id": bet_id,
            "match_id": match_id,
            "result": result,
            "profit_loss": profit_loss,
            "type": "bet_settled"
        }
        
        with open(self.predictions_file, "a") as f:
            f.write(json.dumps(record) + "\n")
        
        self.logger.info(f"Bet settled: {result}, P/L: {profit_loss:.2f}")
    
    def get_prediction_history(self, match_id: str = None) -> List[Dict]:
        """
        Retrieve prediction history
        
        Args:
            match_id: Optional match ID filter
        
        Returns:
            List of prediction records
        """
        records = []
        
        if not self.predictions_file.exists():
            return records
        
        with open(self.predictions_file, "r") as f:
            for line in f:
                if not line.strip():
                    continue
                record = json.loads(line)
                
                if match_id is None or record.get("match_id") == match_id:
                    records.append(record)
        
        return records
    
    def get_bet_history(self, match_id: str = None) -> List[Dict]:
        """
        Retrieve bet history
        
        Args:
            match_id: Optional match ID filter
        
        Returns:
            List of bet records
        """
        records = []
        
        if not self.predictions_file.exists():
            return records
        
        with open(self.predictions_file, "r") as f:
            for line in f:
                if not line.strip():
                    continue
                record = json.loads(line)
                
                if record.get("type") in ["bet_placed", "bet_settled"]:
                    if match_id is None or record.get("match_id") == match_id:
                        records.append(record)
        
        return records


if __name__ == "__main__":
    # Test logging
    logger = setup_logging()
    logger.info("Logging system initialized")
    
    tracker = PredictionTracker()
    tracker.log_prediction(
        "match_123",
        "Arsenal",
        "Chelsea",
        {"home_win_prob": 0.55, "draw_prob": 0.30, "away_win_prob": 0.15},
        "xgboost"
    )
    
    tracker.log_outcome("match_123", "Arsenal", "Chelsea", "home_win", 2, 1)
