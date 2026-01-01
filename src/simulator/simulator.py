"""
Betting simulator core logic
"""
from datetime import datetime
from typing import Dict, List, Optional
from src.simulator.wallet import UserWallet
from src.simulator.odds_fetcher import OddsFetcher
import uuid

class BettingSimulator:
    """Main betting simulator managing users, bets, and matches"""
    
    def __init__(self):
        self.users: Dict[str, UserWallet] = {}
        self.bets: Dict[str, Dict] = {}  # bet_id -> bet details
        self.odds_fetcher = OddsFetcher()
        self.settled_bets: List[Dict] = []
    
    def create_user(self, username: str, initial_balance: float = 10000.0) -> str:
        """
        Create a new user
        
        Returns:
            user_id
        """
        user_id = str(uuid.uuid4())[:8]
        self.users[user_id] = UserWallet(user_id, username, initial_balance)
        return user_id
    
    def get_user(self, user_id: str) -> Optional[UserWallet]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    def place_bet(self, user_id: str, match_id: str, amount: float, bet_type: str) -> Dict:
        """
        Place a bet on a match
        
        Args:
            user_id: User ID
            match_id: Match ID
            amount: Bet amount
            bet_type: 'home', 'draw', or 'away'
            
        Returns:
            Bet confirmation details
        """
        user = self.get_user(user_id)
        if not user:
            return {'success': False, 'message': 'User not found'}
        
        match = self.odds_fetcher.get_match_details(match_id)
        if not match:
            return {'success': False, 'message': 'Match not found'}
        
        if bet_type not in ['home', 'draw', 'away']:
            return {'success': False, 'message': 'Invalid bet type'}
        
        odds = match['odds'][bet_type]
        
        # Place bet
        success, message = user.place_bet(amount, odds, bet_type)
        
        if not success:
            return {'success': False, 'message': message}
        
        # Create bet record
        bet_id = str(uuid.uuid4())[:8]
        self.bets[bet_id] = {
            'id': bet_id,
            'user_id': user_id,
            'username': user.username,
            'match_id': match_id,
            'match': f"{match['home_team']} vs {match['away_team']}",
            'amount': amount,
            'odds': odds,
            'bet_type': bet_type,
            'status': 'pending',
            'created_at': datetime.now().isoformat(),
            'settled_at': None,
            'result': None
        }
        
        return {
            'success': True,
            'message': f'Bet placed successfully',
            'bet_id': bet_id,
            'details': self.bets[bet_id]
        }
    
    def settle_bets(self, match_id: str, result: Optional[str] = None) -> List[Dict]:
        """
        Settle all bets on a match using actual result
        
        Args:
            match_id: Match ID
            result: 'home', 'draw', or 'away' (optional, will fetch if not provided)
            
        Returns:
            List of settled bets
        """
        # If result not provided, fetch from API
        if not result:
            match_result = self.odds_fetcher.get_match_result(match_id)
            if match_result:
                result = match_result['result']
            else:
                return []  # Could not get result
        
        settled = []
        
        for bet_id, bet in list(self.bets.items()):
            if bet['match_id'] == match_id and bet['status'] == 'pending':
                won = bet['bet_type'] == result
                user = self.get_user(bet['user_id'])
                
                profit_loss = user.settle_bet(bet['amount'], bet['odds'], won)
                
                bet['status'] = 'settled'
                bet['result'] = result
                bet['won'] = won
                bet['profit_loss'] = profit_loss
                bet['settled_at'] = datetime.now().isoformat()
                
                settled.append(bet)
                self.settled_bets.append(bet)
        
        return settled
    
    def recharge_user(self, user_id: str, amount: float) -> Dict:
        """Recharge user's account"""
        user = self.get_user(user_id)
        if not user:
            return {'success': False, 'message': 'User not found'}
        
        success, message = user.recharge(amount)
        return {
            'success': success,
            'message': message,
            'balance': user.balance
        }
    
    def get_user_stats(self, user_id: str) -> Optional[Dict]:
        """Get user statistics"""
        user = self.get_user(user_id)
        if not user:
            return None
        
        return user.get_stats()
    
    def get_user_bets(self, user_id: str) -> List[Dict]:
        """Get all bets for a user"""
        user_bets = []
        for bet in self.bets.values():
            if bet['user_id'] == user_id:
                user_bets.append(bet)
        
        return sorted(user_bets, key=lambda x: x['created_at'], reverse=True)
    
    def get_upcoming_matches(self) -> List[Dict]:
        """Get all upcoming matches"""
        return self.odds_fetcher.get_upcoming_matches()
    
    def check_and_settle_match(self, match_id: str) -> Dict:
        """Fetch real match result and settle all bets"""
        match_result = self.odds_fetcher.get_match_result(match_id)
        
        if not match_result:
            return {
                'match_id': match_id,
                'result': None,
                'settled_bets_count': 0,
                'settled_bets': [],
                'error': 'Match result not available yet'
            }
        
        settled_bets = self.settle_bets(match_id, match_result['result'])
        match = self.odds_fetcher.get_match_details(match_id)
        
        return {
            'match_id': match_id,
            'match': f"{match_result['home_team']} vs {match_result['away_team']}",
            'result': match_result['result'],
            'score': f"{match_result['home_goals']}-{match_result['away_goals']}",
            'settled_bets_count': len(settled_bets),
            'settled_bets': settled_bets
        }
    
    def get_leaderboard(self) -> List[Dict]:
        """Get leaderboard of top users"""
        stats = []
        for user in self.users.values():
            user_stats = user.get_stats()
            stats.append(user_stats)
        
        # Sort by net profit/loss
        return sorted(stats, key=lambda x: x['net_profit_loss'], reverse=True)
