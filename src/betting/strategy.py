"""
Betting logic and value bet identification
"""
import logging
from typing import Dict, List, Optional
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class BetType(Enum):
    """Types of bets"""
    HOME_WIN = "home_win"
    DRAW = "draw"
    AWAY_WIN = "away_win"


class BettingStrategy:
    """Strategy for placing bets based on expected value"""
    
    def __init__(self, bankroll: float, min_ev: float = 0.05, unit_size: float = 1.0, 
                 max_unit_size: float = 5.0):
        """
        Initialize betting strategy
        
        Args:
            bankroll: Starting bankroll/capital
            min_ev: Minimum expected value threshold to place bet
            unit_size: Base unit size for betting
            max_unit_size: Maximum unit size to bet
        """
        self.bankroll = bankroll
        self.initial_bankroll = bankroll
        self.min_ev = min_ev
        self.unit_size = unit_size
        self.max_unit_size = max_unit_size
        self.bets_placed = []
    
    def calculate_bet_size(self, ev: float, odds: float, confidence: float = 0.5) -> float:
        """
        Calculate bet size using Kelly Criterion (modified)
        
        Kelly: f = (p * b - q) / b
        where: p = probability, b = odds - 1, q = 1 - p
        
        We use a fractional Kelly (f/2) for safety
        
        Args:
            ev: Expected value
            odds: Decimal odds
            confidence: Confidence score (0-1)
        
        Returns:
            Bet size in units
        """
        if odds <= 1 or ev <= 0:
            return 0
        
        # Kelly criterion calculation
        p = ev / ((odds - 1) * 100)  # Approximate probability from EV
        p = max(0.01, min(0.99, p))  # Clamp between 0.01 and 0.99
        
        b = odds - 1
        q = 1 - p
        
        kelly_fraction = (p * b - q) / b
        
        # Use fractional Kelly (1/4 Kelly for safety)
        fractional_kelly = kelly_fraction / 4
        
        # Adjust by confidence
        kelly_size = max(self.unit_size, fractional_kelly * self.bankroll / 100)
        kelly_size *= confidence
        
        # Cap at max unit size
        kelly_size = min(kelly_size, self.max_unit_size * self.unit_size)
        
        return max(self.unit_size, kelly_size)
    
    def should_place_bet(self, model_prob: float, bookmaker_prob: float, odds: float) -> bool:
        """
        Determine if bet should be placed
        
        Args:
            model_prob: Model predicted probability
            bookmaker_prob: Bookmaker implied probability
            odds: Decimal odds
        
        Returns:
            True if bet should be placed, False otherwise
        """
        if model_prob <= bookmaker_prob:
            return False
        
        # Calculate expected value
        ev = (model_prob * odds) - 1
        
        return ev >= self.min_ev
    
    def place_bet(self, match_id: str, outcome: str, model_prob: float, 
                  bookmaker_prob: float, odds: float, bookmaker: str = "unknown") -> Optional[Dict]:
        """
        Place a bet
        
        Args:
            match_id: Match identifier
            outcome: Bet outcome (home_win, draw, away_win)
            model_prob: Model predicted probability
            bookmaker_prob: Bookmaker implied probability
            odds: Decimal odds
            bookmaker: Bookmaker name
        
        Returns:
            Bet dictionary if placed, None otherwise
        """
        if not self.should_place_bet(model_prob, bookmaker_prob, odds):
            return None
        
        # Calculate bet size
        ev = (model_prob * odds) - 1
        confidence = (model_prob - bookmaker_prob) / bookmaker_prob if bookmaker_prob > 0 else 0
        bet_size = self.calculate_bet_size(ev, odds, min(confidence, 1.0))
        
        if bet_size <= 0:
            return None
        
        # Check if we have enough bankroll
        if bet_size > self.bankroll:
            logger.warning(f"Insufficient bankroll for bet {match_id}: need {bet_size}, have {self.bankroll}")
            return None
        
        # Create bet object
        bet = {
            "match_id": match_id,
            "outcome": outcome,
            "stake": bet_size,
            "odds": odds,
            "bookmaker": bookmaker,
            "model_probability": model_prob,
            "bookmaker_probability": bookmaker_prob,
            "expected_value": ev,
            "roi": (odds - 1) / bet_size if bet_size > 0 else 0,
            "placed_at": datetime.utcnow().isoformat(),
            "result": "pending",
            "profit_loss": 0,
        }
        
        # Deduct from bankroll
        self.bankroll -= bet_size
        
        # Log bet
        self.bets_placed.append(bet)
        logger.info(f"Bet placed: {outcome} on match {match_id}, stake: {bet_size}, EV: {ev:.4f}")
        
        return bet
    
    def settle_bet(self, match_id: str, result: str) -> Optional[float]:
        """
        Settle a bet after match is played
        
        Args:
            match_id: Match identifier
            result: Match result (home_win, draw, away_win)
        
        Returns:
            Profit/loss from the bet
        """
        bet = None
        for b in self.bets_placed:
            if b["match_id"] == match_id:
                bet = b
                break
        
        if not bet or bet["result"] != "pending":
            return None
        
        # Determine if bet won
        bet_won = bet["outcome"] == result
        
        if bet_won:
            profit = bet["stake"] * (bet["odds"] - 1)
            bet["result"] = "won"
        else:
            profit = -bet["stake"]
            bet["result"] = "lost"
        
        bet["profit_loss"] = profit
        self.bankroll += bet["stake"] + profit  # Add back stake and profit/loss
        
        logger.info(f"Bet settled: {match_id}, result: {bet['result']}, P/L: {profit:.2f}")
        
        return profit
    
    def get_statistics(self) -> Dict:
        """
        Get betting statistics
        
        Returns:
            Dictionary with betting metrics
        """
        if not self.bets_placed:
            return {
                "bets_placed": 0,
                "bets_won": 0,
                "bets_lost": 0,
                "bets_pending": 0,
                "win_rate": 0,
                "total_profit_loss": 0,
                "roi": 0,
                "current_bankroll": self.bankroll,
            }
        
        bets_won = sum(1 for b in self.bets_placed if b["result"] == "won")
        bets_lost = sum(1 for b in self.bets_placed if b["result"] == "lost")
        bets_pending = sum(1 for b in self.bets_placed if b["result"] == "pending")
        bets_settled = bets_won + bets_lost
        
        total_profit_loss = sum(b["profit_loss"] for b in self.bets_placed if b["result"] != "pending")
        roi = (total_profit_loss / self.initial_bankroll * 100) if self.initial_bankroll > 0 else 0
        
        return {
            "bets_placed": len(self.bets_placed),
            "bets_won": bets_won,
            "bets_lost": bets_lost,
            "bets_pending": bets_pending,
            "win_rate": bets_won / bets_settled if bets_settled > 0 else 0,
            "total_profit_loss": total_profit_loss,
            "roi": roi,
            "current_bankroll": self.bankroll,
        }


class BetRanker:
    """Rank bets by various criteria"""
    
    @staticmethod
    def rank_by_expected_value(bets: List[Dict]) -> List[Dict]:
        """Rank bets by expected value (highest first)"""
        return sorted(bets, key=lambda x: x.get("expected_value", 0), reverse=True)
    
    @staticmethod
    def rank_by_confidence(bets: List[Dict]) -> List[Dict]:
        """Rank bets by confidence (highest first)"""
        return sorted(bets, key=lambda x: x.get("model_probability", 0), reverse=True)
    
    @staticmethod
    def rank_by_odds(bets: List[Dict]) -> List[Dict]:
        """Rank bets by odds (highest first)"""
        return sorted(bets, key=lambda x: x.get("odds", 0), reverse=True)
    
    @staticmethod
    def filter_bets(bets: List[Dict], min_ev: float = 0.05, min_confidence: float = 0.5) -> List[Dict]:
        """
        Filter bets by criteria
        
        Args:
            bets: List of bets to filter
            min_ev: Minimum expected value
            min_confidence: Minimum confidence (probability)
        
        Returns:
            Filtered list of bets
        """
        return [
            b for b in bets
            if b.get("expected_value", 0) >= min_ev and b.get("model_probability", 0) >= min_confidence
        ]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    strategy = BettingStrategy(bankroll=1000, min_ev=0.05)
    
    # Place a bet
    bet = strategy.place_bet(
        match_id="match_123",
        outcome="home_win",
        model_prob=0.60,
        bookmaker_prob=0.50,
        odds=2.0
    )
    
    if bet:
        print(f"Bet placed: {bet}")
        print(f"Current bankroll: {strategy.bankroll}")
        
        # Settle the bet
        strategy.settle_bet("match_123", "home_win")
        print(f"Stats: {strategy.get_statistics()}")
