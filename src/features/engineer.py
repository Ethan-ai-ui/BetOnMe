"""
Feature engineering module for match prediction
Creates features from match history and team statistics
"""
import numpy as np
import pandas as pd
import logging
from typing import Dict, List, Tuple, Optional
from config.settings import FORM_WINDOW, XG_WINDOW

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """
    Generates features for ML models
    Features include: form, xG, possession, home advantage, etc.
    """
    
    def __init__(self):
        self.form_window = FORM_WINDOW
        self.xg_window = XG_WINDOW
    
    def calculate_team_form(self, team_name: str, matches: List[Dict], window: int = None) -> Dict:
        """
        Calculate recent form for a team
        
        Args:
            team_name: Team name
            matches: List of match dictionaries (sorted by date, oldest first)
            window: Number of recent matches to consider
        
        Returns:
            Dictionary with form metrics
        """
        if window is None:
            window = self.form_window
        
        # Find matches involving this team
        team_matches = []
        for match in matches:
            if match.get("home_team") == team_name or match.get("away_team") == team_name:
                team_matches.append(match)
        
        # Get last N matches
        recent = team_matches[-window:] if len(team_matches) >= window else team_matches
        
        if not recent:
            return {
                "matches_played": 0,
                "wins": 0,
                "draws": 0,
                "losses": 0,
                "goals_for": 0,
                "goals_against": 0,
                "goal_difference": 0,
                "avg_goals_for": 0,
                "avg_goals_against": 0,
                "win_rate": 0,
                "points": 0,
                "points_per_game": 0,
            }
        
        wins, draws, losses = 0, 0, 0
        goals_for, goals_against = 0, 0
        
        for match in recent:
            is_home = match.get("home_team") == team_name
            home_goals = match.get("home_goals", 0)
            away_goals = match.get("away_goals", 0)
            
            if is_home:
                team_goals = home_goals
                opponent_goals = away_goals
            else:
                team_goals = away_goals
                opponent_goals = home_goals
            
            goals_for += team_goals
            goals_against += opponent_goals
            
            if team_goals > opponent_goals:
                wins += 1
            elif team_goals == opponent_goals:
                draws += 1
            else:
                losses += 1
        
        points = wins * 3 + draws * 1
        
        return {
            "matches_played": len(recent),
            "wins": wins,
            "draws": draws,
            "losses": losses,
            "goals_for": goals_for,
            "goals_against": goals_against,
            "goal_difference": goals_for - goals_against,
            "avg_goals_for": goals_for / len(recent) if recent else 0,
            "avg_goals_against": goals_against / len(recent) if recent else 0,
            "win_rate": wins / len(recent) if recent else 0,
            "points": points,
            "points_per_game": points / len(recent) if recent else 0,
        }
    
    def calculate_home_advantage(self, team_name: str, matches: List[Dict], window: int = None) -> Dict:
        """
        Calculate home/away performance splits
        
        Args:
            team_name: Team name
            matches: List of match dictionaries
            window: Number of recent matches to consider
        
        Returns:
            Dictionary with home and away performance
        """
        if window is None:
            window = self.form_window
        
        team_matches = []
        for match in matches:
            if match.get("home_team") == team_name or match.get("away_team") == team_name:
                team_matches.append(match)
        
        recent = team_matches[-window:] if len(team_matches) >= window else team_matches
        
        home_wins, home_draws, home_losses = 0, 0, 0
        away_wins, away_draws, away_losses = 0, 0, 0
        home_goals_for, home_goals_against = 0, 0
        away_goals_for, away_goals_against = 0, 0
        
        for match in recent:
            is_home = match.get("home_team") == team_name
            home_goals = match.get("home_goals", 0)
            away_goals = match.get("away_goals", 0)
            
            if is_home:
                team_goals = home_goals
                opponent_goals = away_goals
                home_goals_for += team_goals
                home_goals_against += opponent_goals
                
                if team_goals > opponent_goals:
                    home_wins += 1
                elif team_goals == opponent_goals:
                    home_draws += 1
                else:
                    home_losses += 1
            else:
                team_goals = away_goals
                opponent_goals = home_goals
                away_goals_for += team_goals
                away_goals_against += opponent_goals
                
                if team_goals > opponent_goals:
                    away_wins += 1
                elif team_goals == opponent_goals:
                    away_draws += 1
                else:
                    away_losses += 1
        
        home_matches = home_wins + home_draws + home_losses
        away_matches = away_wins + away_draws + away_losses
        
        return {
            "home_wins": home_wins,
            "home_draws": home_draws,
            "home_losses": home_losses,
            "home_avg_goals_for": home_goals_for / home_matches if home_matches > 0 else 0,
            "home_avg_goals_against": home_goals_against / home_matches if home_matches > 0 else 0,
            "home_win_rate": home_wins / home_matches if home_matches > 0 else 0,
            "away_wins": away_wins,
            "away_draws": away_draws,
            "away_losses": away_losses,
            "away_avg_goals_for": away_goals_for / away_matches if away_matches > 0 else 0,
            "away_avg_goals_against": away_goals_against / away_matches if away_matches > 0 else 0,
            "away_win_rate": away_wins / away_matches if away_matches > 0 else 0,
        }
    
    def calculate_head_to_head(self, home_team: str, away_team: str, matches: List[Dict], limit: int = 10) -> Dict:
        """
        Calculate head-to-head statistics
        
        Args:
            home_team: Home team name
            away_team: Away team name
            matches: List of match dictionaries
            limit: Number of previous H2H meetings to consider
        
        Returns:
            Dictionary with H2H statistics
        """
        h2h_matches = []
        
        for match in matches:
            if ((match.get("home_team") == home_team and match.get("away_team") == away_team) or
                (match.get("home_team") == away_team and match.get("away_team") == home_team)):
                h2h_matches.append(match)
        
        h2h_matches = h2h_matches[-limit:] if len(h2h_matches) >= limit else h2h_matches
        
        if not h2h_matches:
            return {
                "h2h_matches": 0,
                "h2h_home_wins": 0,
                "h2h_draws": 0,
                "h2h_away_wins": 0,
                "h2h_home_goals_avg": 0,
                "h2h_away_goals_avg": 0,
            }
        
        home_wins, away_wins, draws = 0, 0, 0
        home_goals_total, away_goals_total = 0, 0
        
        for match in h2h_matches:
            home_goals = match.get("home_goals", 0)
            away_goals = match.get("away_goals", 0)
            home_goals_total += home_goals
            away_goals_total += away_goals
            
            if match.get("home_team") == home_team:
                # This was a home match for the current home_team
                if home_goals > away_goals:
                    home_wins += 1
                elif home_goals == away_goals:
                    draws += 1
                else:
                    away_wins += 1
            else:
                # This was an away match for the current home_team (they were away)
                if away_goals > home_goals:
                    home_wins += 1
                elif home_goals == away_goals:
                    draws += 1
                else:
                    away_wins += 1
        
        return {
            "h2h_matches": len(h2h_matches),
            "h2h_home_wins": home_wins,
            "h2h_draws": draws,
            "h2h_away_wins": away_wins,
            "h2h_home_goals_avg": home_goals_total / len(h2h_matches),
            "h2h_away_goals_avg": away_goals_total / len(h2h_matches),
        }
    
    def calculate_xg_stats(self, team_name: str, matches: List[Dict], window: int = None) -> Dict:
        """
        Calculate expected goals (xG) statistics
        
        Args:
            team_name: Team name
            matches: List of match dictionaries with xG data
            window: Number of recent matches to consider
        
        Returns:
            Dictionary with xG metrics
        """
        if window is None:
            window = self.xg_window
        
        team_matches = []
        for match in matches:
            if match.get("home_team") == team_name or match.get("away_team") == team_name:
                team_matches.append(match)
        
        recent = team_matches[-window:] if len(team_matches) >= window else team_matches
        
        xg_for, xg_against = 0, 0
        xg_count = 0
        
        for match in recent:
            is_home = match.get("home_team") == team_name
            
            if is_home:
                if match.get("home_xg"):
                    xg_for += match.get("home_xg", 0)
                    xg_against += match.get("away_xg", 0)
                    xg_count += 1
            else:
                if match.get("away_xg"):
                    xg_for += match.get("away_xg", 0)
                    xg_against += match.get("home_xg", 0)
                    xg_count += 1
        
        return {
            "avg_xg_for": xg_for / xg_count if xg_count > 0 else 0,
            "avg_xg_against": xg_against / xg_count if xg_count > 0 else 0,
            "xg_difference": (xg_for - xg_against) / xg_count if xg_count > 0 else 0,
        }
    
    def create_match_features(self, home_team: str, away_team: str, 
                             matches: List[Dict], include_h2h: bool = True) -> Dict:
        """
        Create a complete feature vector for a match
        
        Args:
            home_team: Home team name
            away_team: Away team name
            matches: List of match dictionaries (historical matches before this one)
            include_h2h: Whether to include head-to-head features
        
        Returns:
            Dictionary with all features for the match
        """
        features = {}
        
        # Home team features
        home_form = self.calculate_team_form(home_team, matches)
        home_h2h = self.calculate_home_advantage(home_team, matches)
        home_xg = self.calculate_xg_stats(home_team, matches)
        
        for key, value in home_form.items():
            features[f"home_{key}"] = value
        for key, value in home_h2h.items():
            features[f"home_{key}"] = value
        for key, value in home_xg.items():
            features[f"home_{key}"] = value
        
        # Away team features
        away_form = self.calculate_team_form(away_team, matches)
        away_h2h = self.calculate_home_advantage(away_team, matches)
        away_xg = self.calculate_xg_stats(away_team, matches)
        
        for key, value in away_form.items():
            features[f"away_{key}"] = value
        for key, value in away_h2h.items():
            features[f"away_{key}"] = value
        for key, value in away_xg.items():
            features[f"away_{key}"] = value
        
        # Head-to-head features
        if include_h2h:
            h2h = self.calculate_head_to_head(home_team, away_team, matches)
            for key, value in h2h.items():
                features[key] = value
        
        # Calculate relative differences (normalized features)
        features["form_difference"] = features.get("home_points_per_game", 0) - features.get("away_points_per_game", 0)
        features["goals_for_difference"] = features.get("home_avg_goals_for", 0) - features.get("away_avg_goals_for", 0)
        features["goals_against_difference"] = features.get("away_avg_goals_against", 0) - features.get("home_avg_goals_against", 0)
        features["xg_difference"] = features.get("home_avg_xg_for", 0) - features.get("away_avg_xg_for", 0)
        
        return features
    
    def create_dataset(self, matches: List[Dict], team_names: List[str]) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Create training dataset from historical matches
        
        Args:
            matches: List of match dictionaries (sorted by date)
            team_names: List of all team names
        
        Returns:
            Tuple of (features DataFrame, labels Series)
        """
        all_features = []
        all_labels = []
        
        for i, match in enumerate(matches):
            # Use only matches before this one for features
            previous_matches = matches[:i]
            
            if len(previous_matches) < 5:  # Skip matches without enough history
                continue
            
            home_team = match.get("home_team")
            away_team = match.get("away_team")
            home_goals = match.get("home_goals")
            away_goals = match.get("away_goals")
            
            if home_goals is None or away_goals is None:  # Skip unplayed matches
                continue
            
            # Create features
            features = self.create_match_features(home_team, away_team, previous_matches)
            all_features.append(features)
            
            # Create label: 0 = away win, 1 = draw, 2 = home win
            if home_goals > away_goals:
                label = 2
            elif home_goals == away_goals:
                label = 1
            else:
                label = 0
            
            all_labels.append(label)
        
        # Convert to DataFrame
        df = pd.DataFrame(all_features)
        series = pd.Series(all_labels)
        
        # Fill NaN values with 0
        df = df.fillna(0)
        
        logger.info(f"Created dataset with {len(df)} samples and {len(df.columns)} features")
        
        return df, series


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    engineer = FeatureEngineer()
    
    # Example: Create features for a match
    sample_matches = [
        {"home_team": "Arsenal", "away_team": "Chelsea", "home_goals": 2, "away_goals": 1, "home_xg": 1.5, "away_xg": 0.8},
        {"home_team": "Manchester United", "away_team": "Arsenal", "home_goals": 1, "away_goals": 1, "home_xg": 1.2, "away_xg": 1.3},
    ]
    
    features = engineer.create_match_features("Arsenal", "Chelsea", sample_matches)
    print("Features:", features)
