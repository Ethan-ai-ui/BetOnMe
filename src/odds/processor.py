"""
Odds processing and probability conversion
"""
import logging
import numpy as np
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class OddsConverter:
    """Convert between different odds formats and probabilities"""
    
    @staticmethod
    def decimal_to_probability(decimal_odds: float) -> float:
        """
        Convert decimal odds to implied probability
        
        Args:
            decimal_odds: Odds in decimal format (e.g., 2.50)
        
        Returns:
            Implied probability (0-1)
        """
        if decimal_odds <= 0:
            return 0
        return 1 / decimal_odds
    
    @staticmethod
    def probability_to_decimal(probability: float) -> float:
        """
        Convert probability to decimal odds
        
        Args:
            probability: Probability (0-1)
        
        Returns:
            Decimal odds
        """
        if probability <= 0 or probability >= 1:
            return np.inf
        return 1 / probability
    
    @staticmethod
    def fractional_to_decimal(fractional_odds: str) -> float:
        """
        Convert fractional odds to decimal
        
        Args:
            fractional_odds: Odds in fractional format (e.g., "5/2")
        
        Returns:
            Decimal odds
        """
        try:
            numerator, denominator = map(float, fractional_odds.split('/'))
            return (numerator + denominator) / denominator
        except (ValueError, ZeroDivisionError):
            return None
    
    @staticmethod
    def american_to_decimal(american_odds: int) -> float:
        """
        Convert American odds to decimal
        
        Args:
            american_odds: American odds (e.g., -110, +200)
        
        Returns:
            Decimal odds
        """
        if american_odds > 0:
            return (american_odds / 100) + 1
        else:
            return (100 / abs(american_odds)) + 1
    
    @staticmethod
    def normalize_probabilities(probs: Dict[str, float]) -> Dict[str, float]:
        """
        Normalize probabilities to sum to 1
        Useful when odds have built-in margin
        
        Args:
            probs: Dictionary with outcome keys and probability values
        
        Returns:
            Normalized probabilities
        """
        total = sum(probs.values())
        if total == 0:
            return probs
        
        return {key: value / total for key, value in probs.items()}


class OddsMargin:
    """Calculate and remove bookmaker margin (vigorish)"""
    
    @staticmethod
    def calculate_margin(home_prob: float, draw_prob: float, away_prob: float) -> float:
        """
        Calculate bookmaker margin (overround)
        
        Args:
            home_prob: Implied probability for home win
            draw_prob: Implied probability for draw
            away_prob: Implied probability for away win
        
        Returns:
            Margin as percentage (0.05 = 5% margin)
        """
        total = home_prob + draw_prob + away_prob
        return total - 1
    
    @staticmethod
    def remove_margin(home_prob: float, draw_prob: float, away_prob: float) -> Dict[str, float]:
        """
        Remove bookmaker margin from probabilities (true probability calculation)
        
        Args:
            home_prob: Implied probability for home win
            draw_prob: Implied probability for draw
            away_prob: Implied probability for away win
        
        Returns:
            Dictionary with true probabilities
        """
        total = home_prob + draw_prob + away_prob
        
        if total == 1:
            return {"home": home_prob, "draw": draw_prob, "away": away_prob}
        
        # Remove margin proportionally
        return {
            "home": home_prob / total,
            "draw": draw_prob / total,
            "away": away_prob / total,
        }


class OddsComparator:
    """Compare model probabilities with bookmaker odds"""
    
    @staticmethod
    def calculate_expected_value(stake: float, odds: float, probability: float) -> float:
        """
        Calculate expected value of a bet
        
        EV = (Probability × Odds) - 1
        
        Args:
            stake: Bet amount
            odds: Decimal odds
            probability: Predicted probability (0-1)
        
        Returns:
            Expected value in currency units
        """
        return stake * ((probability * odds) - 1)
    
    @staticmethod
    def find_value_bets(matches: List[Dict], min_ev: float = 0.05) -> List[Dict]:
        """
        Identify value bets where model probability > bookmaker probability
        
        Args:
            matches: List of match dictionaries with predictions and odds
            min_ev: Minimum expected value threshold
        
        Returns:
            List of value bet opportunities
        """
        value_bets = []
        
        for match in matches:
            predictions = match.get("predictions", {})
            odds_data = match.get("odds", {})
            
            if not predictions or not odds_data:
                continue
            
            # Check home win
            home_win_prob = predictions.get("home_win_prob", 0)
            home_win_odds = odds_data.get("home_win_odds", 0)
            home_implied_prob = OddsConverter.decimal_to_probability(home_win_odds) if home_win_odds > 0 else 0
            
            if home_win_prob > home_implied_prob:
                ev = OddsComparator.calculate_expected_value(1, home_win_odds, home_win_prob)
                if ev >= min_ev:
                    value_bets.append({
                        "match_id": match.get("id"),
                        "outcome": "home_win",
                        "model_probability": home_win_prob,
                        "bookmaker_probability": home_implied_prob,
                        "odds": home_win_odds,
                        "expected_value": ev,
                        "recommended_stake": 1.0,
                    })
            
            # Check draw
            draw_prob = predictions.get("draw_prob", 0)
            draw_odds = odds_data.get("draw_odds", 0)
            draw_implied_prob = OddsConverter.decimal_to_probability(draw_odds) if draw_odds > 0 else 0
            
            if draw_prob > draw_implied_prob:
                ev = OddsComparator.calculate_expected_value(1, draw_odds, draw_prob)
                if ev >= min_ev:
                    value_bets.append({
                        "match_id": match.get("id"),
                        "outcome": "draw",
                        "model_probability": draw_prob,
                        "bookmaker_probability": draw_implied_prob,
                        "odds": draw_odds,
                        "expected_value": ev,
                        "recommended_stake": 1.0,
                    })
            
            # Check away win
            away_win_prob = predictions.get("away_win_prob", 0)
            away_win_odds = odds_data.get("away_win_odds", 0)
            away_implied_prob = OddsConverter.decimal_to_probability(away_win_odds) if away_win_odds > 0 else 0
            
            if away_win_prob > away_implied_prob:
                ev = OddsComparator.calculate_expected_value(1, away_win_odds, away_win_prob)
                if ev >= min_ev:
                    value_bets.append({
                        "match_id": match.get("id"),
                        "outcome": "away_win",
                        "model_probability": away_win_prob,
                        "bookmaker_probability": away_implied_prob,
                        "odds": away_win_odds,
                        "expected_value": ev,
                        "recommended_stake": 1.0,
                    })
        
        return value_bets
    
    @staticmethod
    def rank_bets(value_bets: List[Dict], sort_by: str = "expected_value") -> List[Dict]:
        """
        Rank value bets by expected value or confidence
        
        Args:
            value_bets: List of value bet dictionaries
            sort_by: "expected_value" or "probability"
        
        Returns:
            Sorted list of value bets
        """
        if sort_by == "expected_value":
            return sorted(value_bets, key=lambda x: x.get("expected_value", 0), reverse=True)
        elif sort_by == "probability":
            return sorted(value_bets, key=lambda x: x.get("model_probability", 0), reverse=True)
        else:
            return value_bets


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    converter = OddsConverter()
    prob = converter.decimal_to_probability(2.5)
    print(f"2.5 odds = {prob:.2%} probability")
    
    odds = converter.probability_to_decimal(0.4)
    print(f"40% probability = {odds:.2f} odds")
