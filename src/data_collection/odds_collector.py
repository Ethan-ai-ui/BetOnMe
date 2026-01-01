"""
Odds collection from BetsAPI
API Key: 051bf5485f27da28c69141e032158d4f
"""
import requests
import logging
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

BETS_API_URL = "https://api.betsapi.com/v2"
BETS_API_KEY = "051bf5485f27da28c69141e032158d4f"


class OddsCollector:
    """Collect live odds from BetsAPI"""
    
    def __init__(self, api_key: str = BETS_API_KEY):
        self.api_key = api_key
        self.base_url = BETS_API_URL
    
    def get_upcoming_matches(self, sport_id: int = 1) -> List[Dict]:
        """
        Get upcoming matches
        
        Args:
            sport_id: 1 for soccer/football
        
        Returns:
            List of upcoming matches
        """
        try:
            url = f"{self.base_url}/events/upcoming"
            params = {
                'token': self.api_key,
                'sport_id': sport_id
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('success') == 1:
                events = data.get('events', [])
                logger.info(f"Fetched {len(events)} upcoming matches")
                return events
            else:
                logger.error(f"API error: {data.get('error')}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching upcoming matches: {e}")
            return []
    
    def get_match_odds(self, event_id: int) -> Dict:
        """
        Get odds for a specific match
        
        Args:
            event_id: Match event ID
        
        Returns:
            Dictionary with odds data
        """
        try:
            url = f"{self.base_url}/event/view"
            params = {
                'token': self.api_key,
                'event_id': event_id
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('success') == 1:
                event = data.get('event', {})
                odds = event.get('odds', {})
                
                return {
                    'event_id': event_id,
                    'home_team': event.get('home', {}).get('name'),
                    'away_team': event.get('away', {}).get('name'),
                    'odds_1x2': odds.get('1x2', []),  # Home, Draw, Away
                    'odds_over_under': odds.get('over_under', []),
                    'odds_asian_handicap': odds.get('asian_handicap', []),
                    'bookmakers': list(odds.keys()) if odds else [],
                    'timestamp': datetime.utcnow()
                }
            else:
                logger.error(f"API error: {data.get('error')}")
                return {}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching odds for event {event_id}: {e}")
            return {}
    
    def parse_1x2_odds(self, odds_data: List) -> Dict:
        """
        Parse 1X2 odds (Home, Draw, Away)
        
        Args:
            odds_data: List of odds from API
        
        Returns:
            Dictionary with home_odds, draw_odds, away_odds
        """
        if not odds_data or len(odds_data) == 0:
            return {'home': 0, 'draw': 0, 'away': 0}
        
        # 1X2 odds are typically [home, draw, away]
        try:
            home = float(odds_data[0]) if len(odds_data) > 0 else 0
            draw = float(odds_data[1]) if len(odds_data) > 1 else 0
            away = float(odds_data[2]) if len(odds_data) > 2 else 0
            
            return {
                'home': home,
                'draw': draw,
                'away': away
            }
        except (ValueError, IndexError):
            return {'home': 0, 'draw': 0, 'away': 0}
    
    def calculate_implied_probability(self, odds: float) -> float:
        """
        Calculate implied probability from decimal odds
        
        Args:
            odds: Decimal odds
        
        Returns:
            Implied probability (0-1)
        """
        if odds <= 0:
            return 0
        return 1 / odds
    
    def get_best_odds(self, event_id: int) -> Dict:
        """
        Get best available odds for a match across all bookmakers
        
        Args:
            event_id: Match event ID
        
        Returns:
            Dictionary with best odds
        """
        try:
            match_odds = self.get_match_odds(event_id)
            
            if not match_odds:
                return {}
            
            odds_1x2 = match_odds.get('odds_1x2', [])
            parsed = self.parse_1x2_odds(odds_1x2)
            
            return {
                'event_id': event_id,
                'home_team': match_odds.get('home_team'),
                'away_team': match_odds.get('away_team'),
                'home_odds': parsed['home'],
                'draw_odds': parsed['draw'],
                'away_odds': parsed['away'],
                'home_probability': self.calculate_implied_probability(parsed['home']),
                'draw_probability': self.calculate_implied_probability(parsed['draw']),
                'away_probability': self.calculate_implied_probability(parsed['away']),
                'timestamp': datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Error processing odds for event {event_id}: {e}")
            return {}


def get_sample_odds() -> List[Dict]:
    """
    Get sample odds data for demo/testing
    These are realistic football match odds
    """
    return [
        {
            'match_id': 1,
            'home_team': 'Arsenal',
            'away_team': 'Chelsea',
            'home_odds': 1.85,
            'draw_odds': 3.40,
            'away_odds': 4.20,
            'home_probability': 0.541,
            'draw_probability': 0.294,
            'away_probability': 0.238,
        },
        {
            'match_id': 2,
            'home_team': 'Manchester City',
            'away_team': 'Liverpool',
            'home_odds': 2.15,
            'draw_odds': 3.20,
            'away_odds': 3.50,
            'home_probability': 0.465,
            'draw_probability': 0.313,
            'away_probability': 0.286,
        },
        {
            'match_id': 3,
            'home_team': 'Manchester United',
            'away_team': 'Tottenham',
            'home_odds': 2.05,
            'draw_odds': 3.30,
            'away_odds': 3.70,
            'home_probability': 0.488,
            'draw_probability': 0.303,
            'away_probability': 0.270,
        },
        {
            'match_id': 4,
            'home_team': 'Brighton',
            'away_team': 'Newcastle',
            'home_odds': 2.50,
            'draw_odds': 3.10,
            'away_odds': 2.90,
            'home_probability': 0.400,
            'draw_probability': 0.323,
            'away_probability': 0.345,
        },
        {
            'match_id': 5,
            'home_team': 'Fulham',
            'away_team': 'Aston Villa',
            'home_odds': 2.60,
            'draw_odds': 3.20,
            'away_odds': 2.75,
            'home_probability': 0.385,
            'draw_probability': 0.313,
            'away_probability': 0.364,
        },
    ]
