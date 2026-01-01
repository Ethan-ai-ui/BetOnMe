"""
Backtesting framework for evaluating betting strategies
"""
import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from src.betting.strategy import BettingStrategy
from src.odds.processor import OddsConverter

logger = logging.getLogger(__name__)


class Backtester:
    """Backtest betting strategies on historical data"""
    
    def __init__(self, initial_bankroll: float = 1000):
        self.initial_bankroll = initial_bankroll
        self.bankroll = initial_bankroll
        self.trades = []
        self.daily_stats = []
    
    def run_backtest(self, matches: List[Dict], predictions: List[Dict], 
                     odds_data: List[Dict], min_ev: float = 0.05) -> Dict:
        """
        Run backtest on historical matches
        
        Args:
            matches: List of historical matches with results
            predictions: List of model predictions for each match
            odds_data: Historical odds for each match
            min_ev: Minimum expected value threshold
        
        Returns:
            Dictionary with backtest results
        """
        strategy = BettingStrategy(self.initial_bankroll, min_ev=min_ev)
        
        # Process each match
        for match in matches:
            match_id = match.get("id")
            
            # Get prediction
            pred = next((p for p in predictions if p.get("match_id") == match_id), None)
            if not pred:
                continue
            
            # Get odds
            odds = next((o for o in odds_data if o.get("match_id") == match_id), None)
            if not odds:
                continue
            
            # Determine actual result
            actual_result = self._get_match_result(match)
            
            # Place bets on value opportunities
            self._place_bets_for_match(strategy, match_id, pred, odds)
            
            # Settle any pending bets
            self._settle_match_bets(strategy, match_id, actual_result)
        
        # Generate report
        return self._generate_report(strategy)
    
    def _get_match_result(self, match: Dict) -> str:
        """Get actual match result"""
        home_goals = match.get("home_goals")
        away_goals = match.get("away_goals")
        
        if home_goals is None or away_goals is None:
            return None
        
        if home_goals > away_goals:
            return "home_win"
        elif home_goals == away_goals:
            return "draw"
        else:
            return "away_win"
    
    def _place_bets_for_match(self, strategy: BettingStrategy, match_id: str, 
                             prediction: Dict, odds_data: Dict):
        """Place bets for a match"""
        
        # Check home win
        if prediction.get("home_win_prob", 0) > 0:
            home_odds = odds_data.get("home_win_odds", 0)
            if home_odds > 0:
                home_implied = OddsConverter.decimal_to_probability(home_odds)
                strategy.place_bet(
                    match_id=match_id,
                    outcome="home_win",
                    model_prob=prediction.get("home_win_prob"),
                    bookmaker_prob=home_implied,
                    odds=home_odds
                )
        
        # Check draw
        if prediction.get("draw_prob", 0) > 0:
            draw_odds = odds_data.get("draw_odds", 0)
            if draw_odds > 0:
                draw_implied = OddsConverter.decimal_to_probability(draw_odds)
                strategy.place_bet(
                    match_id=match_id,
                    outcome="draw",
                    model_prob=prediction.get("draw_prob"),
                    bookmaker_prob=draw_implied,
                    odds=draw_odds
                )
        
        # Check away win
        if prediction.get("away_win_prob", 0) > 0:
            away_odds = odds_data.get("away_win_odds", 0)
            if away_odds > 0:
                away_implied = OddsConverter.decimal_to_probability(away_odds)
                strategy.place_bet(
                    match_id=match_id,
                    outcome="away_win",
                    model_prob=prediction.get("away_win_prob"),
                    bookmaker_prob=away_implied,
                    odds=away_odds
                )
    
    def _settle_match_bets(self, strategy: BettingStrategy, match_id: str, result: str):
        """Settle bets for a match"""
        if result:
            strategy.settle_bet(match_id, result)
    
    def _generate_report(self, strategy: BettingStrategy) -> Dict:
        """Generate backtest report"""
        stats = strategy.get_statistics()
        
        report = {
            "initial_bankroll": self.initial_bankroll,
            "final_bankroll": strategy.bankroll,
            "total_return": strategy.bankroll - self.initial_bankroll,
            "roi_percent": ((strategy.bankroll - self.initial_bankroll) / self.initial_bankroll * 100) if self.initial_bankroll > 0 else 0,
            "bets_placed": stats["bets_placed"],
            "bets_won": stats["bets_won"],
            "bets_lost": stats["bets_lost"],
            "win_rate": stats["win_rate"],
            "total_staked": sum(b["stake"] for b in strategy.bets_placed),
            "total_profit_loss": stats["total_profit_loss"],
            "average_odds": np.mean([b["odds"] for b in strategy.bets_placed]) if strategy.bets_placed else 0,
            "average_ev": np.mean([b["expected_value"] for b in strategy.bets_placed]) if strategy.bets_placed else 0,
            "sharpe_ratio": self._calculate_sharpe_ratio(strategy.bets_placed),
            "max_drawdown": self._calculate_max_drawdown(strategy.bets_placed),
        }
        
        return report
    
    def _calculate_sharpe_ratio(self, bets: List[Dict]) -> float:
        """Calculate Sharpe ratio for returns"""
        if not bets:
            return 0
        
        returns = [b["profit_loss"] for b in bets if b["result"] != "pending"]
        if not returns or len(returns) < 2:
            return 0
        
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0
        
        return mean_return / std_return * np.sqrt(252)  # Annualize
    
    def _calculate_max_drawdown(self, bets: List[Dict]) -> float:
        """Calculate maximum drawdown"""
        if not bets:
            return 0
        
        cumulative = [self.initial_bankroll]
        for bet in bets:
            if bet["result"] != "pending":
                cumulative.append(cumulative[-1] + bet["profit_loss"])
        
        cumulative = np.array(cumulative)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        
        return float(np.min(drawdown)) if len(drawdown) > 0 else 0


class BacktestAnalyzer:
    """Analyze backtest results"""
    
    @staticmethod
    def compare_models(backtest_results: Dict[str, Dict]) -> pd.DataFrame:
        """
        Compare results across multiple models
        
        Args:
            backtest_results: Dictionary mapping model names to backtest reports
        
        Returns:
            DataFrame comparing models
        """
        comparison = []
        
        for model_name, report in backtest_results.items():
            comparison.append({
                "model": model_name,
                "roi": report.get("roi_percent", 0),
                "win_rate": report.get("win_rate", 0),
                "bets_placed": report.get("bets_placed", 0),
                "sharpe_ratio": report.get("sharpe_ratio", 0),
                "max_drawdown": report.get("max_drawdown", 0),
                "final_bankroll": report.get("final_bankroll", 0),
            })
        
        return pd.DataFrame(comparison)
    
    @staticmethod
    def plot_equity_curve(bets: List[Dict], initial_bankroll: float = 1000):
        """
        Plot equity curve over time
        
        Args:
            bets: List of settled bets
            initial_bankroll: Starting bankroll
        """
        import matplotlib.pyplot as plt
        
        equity = [initial_bankroll]
        for bet in bets:
            if bet["result"] != "pending":
                equity.append(equity[-1] + bet["profit_loss"])
        
        plt.figure(figsize=(12, 6))
        plt.plot(equity)
        plt.title("Equity Curve")
        plt.xlabel("Bet Number")
        plt.ylabel("Bankroll ($)")
        plt.grid(True)
        plt.show()
    
    @staticmethod
    def calculate_confidence_intervals(bets: List[Dict], confidence: float = 0.95) -> Tuple[float, float]:
        """
        Calculate confidence intervals for returns
        
        Args:
            bets: List of settled bets
            confidence: Confidence level (0.95 for 95%)
        
        Returns:
            Tuple of (lower_bound, upper_bound)
        """
        from scipy import stats
        
        returns = [b["profit_loss"] for b in bets if b["result"] != "pending"]
        
        if not returns:
            return (0, 0)
        
        mean = np.mean(returns)
        sem = stats.sem(returns)
        margin = sem * stats.t.ppf((1 + confidence) / 2, len(returns) - 1)
        
        return (mean - margin, mean + margin)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    backtester = Backtester(initial_bankroll=1000)
    
    # Prepare data (this would come from your database)
    matches = []
    predictions = []
    odds_data = []
    
    # Run backtest
    # report = backtester.run_backtest(matches, predictions, odds_data)
    # print(f"Backtest Report: {report}")
