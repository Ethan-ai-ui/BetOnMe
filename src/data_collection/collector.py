"""
Data collection module for Premier League data
Uses football-data.co.uk API as primary source
"""
import requests
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from config.settings import FOOTBALL_DATA_API_KEY

logger = logging.getLogger(__name__)

# Football Data API configuration
FOOTBALL_DATA_API_URL = "https://api.football-data.org/v4"
PREMIER_LEAGUE_ID = 39  # Premier League ID in API


class FootballDataCollector:
    """Collect data from football-data.co.uk API"""
    
    def __init__(self, api_key: str = FOOTBALL_DATA_API_KEY):
        self.api_key = api_key
        self.headers = {"X-Auth-Token": api_key}
        self.base_url = FOOTBALL_DATA_API_URL
    
    def get_teams(self) -> List[Dict]:
        """Get all Premier League teams"""
        try:
            url = f"{self.base_url}/competitions/{PREMIER_LEAGUE_ID}/teams"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            teams = []
            for team in data.get("teams", []):
                teams.append({
                    "api_id": team["id"],
                    "name": team["name"],
                    "abbreviation": team.get("tla", ""),
                })
            
            logger.info(f"Fetched {len(teams)} teams")
            return teams
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching teams: {e}")
            return []
    
    def get_matches(self, season: str = "2024") -> List[Dict]:
        """
        Get all matches for a season
        
        Args:
            season: Season year (e.g., "2024" for 2024-25 season)
        
        Returns:
            List of match dictionaries
        """
        try:
            url = f"{self.base_url}/competitions/{PREMIER_LEAGUE_ID}/matches"
            params = {"season": season}
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            matches = []
            for match in data.get("matches", []):
                matches.append({
                    "api_id": match["id"],
                    "home_team": match["homeTeam"]["name"],
                    "home_team_id": match["homeTeam"]["id"],
                    "away_team": match["awayTeam"]["name"],
                    "away_team_id": match["awayTeam"]["id"],
                    "match_date": match["utcDate"],
                    "status": match["status"],
                    "home_goals": match["score"]["fullTime"]["home"],
                    "away_goals": match["score"]["fullTime"]["away"],
                })
            
            logger.info(f"Fetched {len(matches)} matches for season {season}")
            return matches
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching matches: {e}")
            return []
    
    def get_match_details(self, match_id: int) -> Optional[Dict]:
        """
        Get detailed statistics for a specific match
        
        Args:
            match_id: Match ID from API
        
        Returns:
            Dictionary with match details
        """
        try:
            url = f"{self.base_url}/matches/{match_id}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            return {
                "api_id": data["id"],
                "home_team": data["homeTeam"]["name"],
                "away_team": data["awayTeam"]["name"],
                "match_date": data["utcDate"],
                "status": data["status"],
                "home_goals": data["score"]["fullTime"]["home"],
                "away_goals": data["score"]["fullTime"]["away"],
                "home_xg": data.get("homeTeam", {}).get("expectedGoals"),
                "away_xg": data.get("awayTeam", {}).get("expectedGoals"),
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching match {match_id} details: {e}")
            return None
    
    def get_upcoming_matches(self, days_ahead: int = 7) -> List[Dict]:
        """
        Get upcoming matches in the next N days
        
        Args:
            days_ahead: Number of days to look ahead
        
        Returns:
            List of upcoming match dictionaries
        """
        try:
            date_from = datetime.utcnow().isoformat()
            date_to = (datetime.utcnow() + timedelta(days=days_ahead)).isoformat()
            
            url = f"{self.base_url}/competitions/{PREMIER_LEAGUE_ID}/matches"
            params = {
                "status": "SCHEDULED",
                "dateFrom": date_from,
                "dateTo": date_to
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            matches = []
            for match in data.get("matches", []):
                matches.append({
                    "api_id": match["id"],
                    "home_team": match["homeTeam"]["name"],
                    "away_team": match["awayTeam"]["name"],
                    "match_date": match["utcDate"],
                    "status": match["status"],
                })
            
            logger.info(f"Fetched {len(matches)} upcoming matches")
            return matches
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching upcoming matches: {e}")
            return []


class OddsCollector:
    """
    Collect odds from bookmakers
    Note: Implement actual APIs for real bookmakers
    """
    
    def __init__(self):
        pass
    
    def get_odds(self, home_team: str, away_team: str, bookmaker: str = "pinnacle") -> Optional[Dict]:
        """
        Get odds for a match from a specific bookmaker
        
        This is a placeholder - implement actual bookmaker API integrations
        Common providers:
        - Pinnacle Sports: https://docs.pinnacleapi.com/
        - Betfair Exchange: https://developer.betfair.com/
        - Bet365: Web scraping required
        
        Args:
            home_team: Home team name
            away_team: Away team name
            bookmaker: Bookmaker name
        
        Returns:
            Dictionary with odds (home_win, draw, away_win)
        """
        logger.warning(f"Odds collection for {bookmaker} not implemented yet")
        return None
    
    def get_multiple_bookmaker_odds(self, home_team: str, away_team: str) -> Dict[str, Dict]:
        """
        Get odds from multiple bookmakers
        
        Args:
            home_team: Home team name
            away_team: Away team name
        
        Returns:
            Dictionary with odds from each bookmaker
        """
        result = {}
        bookmakers = ["pinnacle", "betfair", "bet365"]
        
        for bookmaker in bookmakers:
            odds = self.get_odds(home_team, away_team, bookmaker)
            if odds:
                result[bookmaker] = odds
        
        return result


class MatchDataProcessor:
    """Process and clean raw match data"""
    
    @staticmethod
    def calculate_form(matches: List[Dict], team_name: str, window: int = 6) -> Dict:
        """
        Calculate team form from recent matches
        
        Args:
            matches: List of match dictionaries
            team_name: Team name to analyze
            window: Number of recent matches to consider
        
        Returns:
            Dictionary with form statistics
        """
        relevant_matches = []
        
        for match in matches:
            if match["home_team"] == team_name or match["away_team"] == team_name:
                relevant_matches.append(match)
        
        # Take most recent matches
        recent = relevant_matches[-window:] if len(relevant_matches) >= window else relevant_matches
        
        if not recent:
            return {}
        
        wins = 0
        draws = 0
        losses = 0
        goals_for = 0
        goals_against = 0
        
        for match in recent:
            is_home = match["home_team"] == team_name
            home_goals = match["home_goals"]
            away_goals = match["away_goals"]
            
            if is_home:
                goals_for += home_goals
                goals_against += away_goals
                
                if home_goals > away_goals:
                    wins += 1
                elif home_goals == away_goals:
                    draws += 1
                else:
                    losses += 1
            else:
                goals_for += away_goals
                goals_against += home_goals
                
                if away_goals > home_goals:
                    wins += 1
                elif away_goals == home_goals:
                    draws += 1
                else:
                    losses += 1
        
        return {
            "wins": wins,
            "draws": draws,
            "losses": losses,
            "goals_for": goals_for,
            "goals_against": goals_against,
            "goal_difference": goals_for - goals_against,
            "avg_goals_for": goals_for / len(recent) if recent else 0,
            "avg_goals_against": goals_against / len(recent) if recent else 0,
            "win_rate": wins / len(recent) if recent else 0,
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    collector = FootballDataCollector()
    
    # Get teams
    teams = collector.get_teams()
    print(f"Found {len(teams)} teams")
    
    # Get recent matches
    matches = collector.get_matches(season="2024")
    print(f"Found {len(matches)} matches")
    
    # Get upcoming matches
    upcoming = collector.get_upcoming_matches(days_ahead=7)
    print(f"Found {len(upcoming)} upcoming matches")
