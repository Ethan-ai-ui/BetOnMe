"""
Betting odds fetcher from real sports betting data
"""
import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
import os

class OddsFetcher:
    """Fetch real betting odds and fixtures from live APIs"""
    
    # BetsAPI for live odds
    BETS_API_URL = "https://api.betsapi.com/v2"
    BETS_API_KEY = "051bf5485f27da28c69141e032158d4f"  # From your existing code
    
    # Football-data.org for fixture info
    FOOTBALL_API_URL = "https://api.football-data.org/v4"
    FOOTBALL_API_KEY = os.getenv('FOOTBALL_DATA_API_KEY', None)
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or self.BETS_API_KEY
        self.cache = {}
        self.cache_time = {}
    
    def get_upcoming_matches(self) -> List[Dict]:
        """
        Get upcoming football matches with real odds and fixture times
        Falls back to sample data if API unavailable
        """
        try:
            # Try to get real upcoming matches
            return self._fetch_real_matches()
        except Exception as e:
            print(f"Warning: Could not fetch real fixtures ({e}). Using sample data.")
            return self._get_sample_matches()
    
    def _fetch_real_matches(self) -> List[Dict]:
        """Fetch real upcoming matches from BetsAPI"""
        try:
            # Get upcoming Premier League matches
            url = f"{self.BETS_API_URL}/events/upcoming"
            params = {
                'token': self.BETS_API_KEY,
                'sport_id': 1,  # Football
                'league_id': 148,  # Premier League
                'limit': 10
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            matches = []
            if data.get('success') and data.get('results'):
                for match in data['results'][:10]:
                    try:
                        match_data = {
                            'id': str(match['event_id']),
                            'home_team': match.get('home', {}).get('name', 'Home'),
                            'away_team': match.get('away', {}).get('name', 'Away'),
                            'kickoff': datetime.fromtimestamp(match['start_ts']).isoformat() if match.get('start_ts') else None,
                            'league': 'Premier League',
                            'status': match.get('status', 'pending'),
                            'odds': self._get_match_odds(str(match['event_id']))
                        }
                        if match_data['kickoff']:
                            matches.append(match_data)
                    except Exception as e:
                        print(f"Error processing match: {e}")
                        continue
            
            if matches:
                print(f"✅ Loaded {len(matches)} real matches from API")
                return matches
            else:
                print("⚠️ No real matches found, using sample data")
                return self._get_sample_matches()
            
        except Exception as e:
            print(f"❌ Error fetching from BetsAPI: {e}. Using sample data.")
            return self._get_sample_matches()
    
    def _get_match_odds(self, match_id: str) -> Dict[str, float]:
        """Get odds for a specific match"""
        try:
            url = f"{self.BETS_API_URL}/events/odds"
            params = {
                'token': self.BETS_API_KEY,
                'event_id': match_id,
                'odds_market': '1x2'  # Win/Draw/Loss
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            if data.get('success') and data.get('odds'):
                odds_list = data['odds'][0] if data['odds'] else {}
                return {
                    'home': float(odds_list.get('1x2', {}).get('home', 1.90)),
                    'draw': float(odds_list.get('1x2', {}).get('draw', 3.40)),
                    'away': float(odds_list.get('1x2', {}).get('away', 3.50))
                }
            
            return {'home': 1.90, 'draw': 3.40, 'away': 3.50}
            
        except Exception as e:
            print(f"Error fetching odds: {e}")
            return {'home': 1.90, 'draw': 3.40, 'away': 3.50}
    
    def _get_sample_matches(self) -> List[Dict]:
        """Return realistic sample matches for demonstration"""
        return [
            {
                'id': '1',
                'home_team': 'Manchester United',
                'away_team': 'Liverpool',
                'kickoff': (datetime.now() + timedelta(days=2)).isoformat(),
                'league': 'Premier League',
                'odds': {
                    'home': 2.10,  # Home team win
                    'draw': 3.40,   # Draw
                    'away': 3.50    # Away team win
                }
            },
            {
                'id': '2',
                'home_team': 'Arsenal',
                'away_team': 'Chelsea',
                'kickoff': (datetime.now() + timedelta(days=2)).isoformat(),
                'league': 'Premier League',
                'odds': {
                    'home': 1.95,
                    'draw': 3.60,
                    'away': 3.80
                }
            },
            {
                'id': '3',
                'home_team': 'Manchester City',
                'away_team': 'Tottenham',
                'kickoff': (datetime.now() + timedelta(days=3)).isoformat(),
                'league': 'Premier League',
                'odds': {
                    'home': 1.65,
                    'draw': 4.20,
                    'away': 5.50
                }
            },
            {
                'id': '4',
                'home_team': 'Brighton',
                'away_team': 'Newcastle',
                'kickoff': (datetime.now() + timedelta(days=3)).isoformat(),
                'league': 'Premier League',
                'odds': {
                    'home': 2.30,
                    'draw': 3.30,
                    'away': 3.10
                }
            },
            {
                'id': '5',
                'home_team': 'West Ham',
                'away_team': 'Aston Villa',
                'kickoff': (datetime.now() + timedelta(days=4)).isoformat(),
                'league': 'Premier League',
                'odds': {
                    'home': 2.40,
                    'draw': 3.20,
                    'away': 2.95
                }
            },
            {
                'id': '6',
                'home_team': 'Fulham',
                'away_team': 'Crystal Palace',
                'kickoff': (datetime.now() + timedelta(days=4)).isoformat(),
                'league': 'Premier League',
                'odds': {
                    'home': 2.00,
                    'draw': 3.50,
                    'away': 3.75
                }
            }
        ]
    
    def get_match_details(self, match_id: str) -> Optional[Dict]:
        """Get detailed information about a specific match"""
        matches = self.get_upcoming_matches()
        for match in matches:
            if match['id'] == match_id:
                return match
        return None
    
        """Get actual match result from API"""
        try:
            url = f"{self.BETS_API_URL}/events/view"
            params = {
                'token': self.BETS_API_KEY,
                'event_id': match_id
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            if data.get('success') and data.get('results'):
                event = data['results']
                home_goals = event.get('home', {}).get('goals')
                away_goals = event.get('away', {}).get('goals')
                status = event.get('status')
                
                if home_goals is not None and away_goals is not None:
                    if home_goals > away_goals:
                        result = 'home'
                    elif away_goals > home_goals:
                        result = 'away'
                    else:
                        result = 'draw'
                    
                    return {
                        'result': result,
                        'home_goals': home_goals,
                        'away_goals': away_goals,
                        'status': status,
                        'home_team': event.get('home', {}).get('name'),
                        'away_team': event.get('away', {}).get('name')
                    }
            
            return None
            
        except Exception as e:
            print(f"Error fetching match result: {e}")
            return None
    
    def simulate_match_result(self, match_id: str) -> str:
        """
        Simulate match result based on odds
        Returns: 'home', 'draw', or 'away'
        """
        import random
        match = self.get_match_details(match_id)
        
        if not match:
            return 'draw'
        
        odds = match['odds']
        # Convert decimal odds to implied probability (simplified)
        # In reality: probability = 1 / odds (roughly)
        
        total_prob = 1/odds['home'] + 1/odds['draw'] + 1/odds['away']
        
        home_prob = (1/odds['home']) / total_prob
        draw_prob = (1/odds['draw']) / total_prob
        
        rand = random.random()
        
        if rand < home_prob:
            return 'home'
        elif rand < home_prob + draw_prob:
            return 'draw'
        else:
            return 'away'
