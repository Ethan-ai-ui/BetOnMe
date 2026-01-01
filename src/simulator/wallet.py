"""
User wallet management for betting simulator
"""
from datetime import datetime
from typing import Dict, Tuple

class UserWallet:
    """Manage user's dummy money and betting accounts"""
    
    def __init__(self, user_id: str, username: str, initial_balance: float = 10000.0):
        self.user_id = user_id
        self.username = username
        self.balance = initial_balance
        self.initial_balance = initial_balance
        self.total_wagered = 0.0
        self.total_winnings = 0.0
        self.total_losses = 0.0
        self.bet_count = 0
        self.win_count = 0
        self.created_at = datetime.now()
        self.recharge_count = 0
    
    def place_bet(self, amount: float, odds: float, bet_type: str) -> Tuple[bool, str]:
        """
        Place a bet and deduct from balance
        
        Args:
            amount: Bet amount
            odds: Odds for the bet (decimal)
            bet_type: Type of bet (win/loss/draw)
            
        Returns:
            (success, message)
        """
        if amount <= 0:
            return False, "Bet amount must be positive"
        
        if amount > self.balance:
            return False, f"Insufficient funds. Balance: ${self.balance:.2f}, Bet: ${amount:.2f}"
        
        self.balance -= amount
        self.total_wagered += amount
        self.bet_count += 1
        
        return True, f"Bet placed: ${amount:.2f} at {odds:.2f} odds"
    
    def settle_bet(self, amount: float, odds: float, won: bool) -> float:
        """
        Settle a bet and update balance
        
        Args:
            amount: Original bet amount
            odds: Odds of the bet
            won: Whether the bet won
            
        Returns:
            Net profit/loss
        """
        if won:
            winnings = amount * odds
            self.balance += winnings
            self.total_winnings += winnings
            self.win_count += 1
            profit = winnings - amount
            return profit
        else:
            self.total_losses += amount
            return -amount
    
    def recharge(self, amount: float) -> Tuple[bool, str]:
        """
        Recharge account with fresh dummy money
        
        Args:
            amount: Amount to recharge
            
        Returns:
            (success, message)
        """
        if amount <= 0:
            return False, "Recharge amount must be positive"
        
        old_balance = self.balance
        self.balance += amount
        self.recharge_count += 1
        
        return True, f"Recharged ${amount:.2f}. New balance: ${self.balance:.2f}"
    
    def get_stats(self) -> Dict:
        """Get wallet statistics"""
        return {
            'username': self.username,
            'balance': round(self.balance, 2),
            'initial_balance': round(self.initial_balance, 2),
            'total_wagered': round(self.total_wagered, 2),
            'total_winnings': round(self.total_winnings, 2),
            'total_losses': round(self.total_losses, 2),
            'net_profit_loss': round(self.total_winnings - self.total_losses, 2),
            'bet_count': self.bet_count,
            'win_count': self.win_count,
            'win_rate': round((self.win_count / self.bet_count * 100) if self.bet_count > 0 else 0, 2),
            'recharge_count': self.recharge_count,
            'created_at': self.created_at.isoformat()
        }
    
    def is_bankrupt(self) -> bool:
        """Check if user has zero balance"""
        return self.balance <= 0
    
    def reset(self):
        """Reset wallet to initial state"""
        self.balance = self.initial_balance
        self.total_wagered = 0.0
        self.total_winnings = 0.0
        self.total_losses = 0.0
        self.bet_count = 0
        self.win_count = 0
        self.recharge_count = 0
