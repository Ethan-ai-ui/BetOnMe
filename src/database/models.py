"""
Database models for BetOnMe
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from config.settings import DATABASE_URL

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    balance = Column(Float, default=1000.0)  # Starting bankroll
    total_profit_loss = Column(Float, default=0.0)
    bets_placed = Column(Integer, default=0)
    bets_won = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    predictions = relationship("UserPrediction", back_populates="user", cascade="all, delete-orphan")
    bets = relationship("UserBet", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username}>"


class Team(Base):
    __tablename__ = "teams"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    api_id = Column(Integer, unique=True)  # External API ID
    abbreviation = Column(String(10))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    home_matches = relationship("Match", foreign_keys="Match.home_team_id")
    away_matches = relationship("Match", foreign_keys="Match.away_team_id")
    stats = relationship("TeamStats", back_populates="team")
    
    def __repr__(self):
        return f"<Team {self.name}>"


class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True)
    api_id = Column(String(50), unique=True)  # External API ID
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    match_date = Column(DateTime, nullable=False)
    
    # Results
    home_goals = Column(Integer)
    away_goals = Column(Integer)
    home_xg = Column(Float)  # Expected goals
    away_xg = Column(Float)
    possession_home = Column(Float)  # Percentage
    possession_away = Column(Float)
    shots_on_target_home = Column(Integer)
    shots_on_target_away = Column(Integer)
    
    # Status
    status = Column(String(20), default="scheduled")  # scheduled, live, finished, postponed
    is_finished = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])
    odds = relationship("Odds", back_populates="match", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="match", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Match {self.home_team.name} vs {self.away_team.name}>"


class Odds(Base):
    __tablename__ = "odds"
    
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    bookmaker = Column(String(50), nullable=False)  # bet365, betfair, pinnacle, etc.
    
    # Decimal odds
    home_win_odds = Column(Float)
    draw_odds = Column(Float)
    away_win_odds = Column(Float)
    
    # Implied probabilities
    home_win_prob = Column(Float)
    draw_prob = Column(Float)
    away_win_prob = Column(Float)
    
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    match = relationship("Match", back_populates="odds")
    
    def __repr__(self):
        return f"<Odds {self.bookmaker} for Match {self.match_id}>"


class TeamStats(Base):
    __tablename__ = "team_stats"
    
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    
    # Season/period stats
    season = Column(String(10))  # e.g., "2023-24"
    
    # Form stats (recent matches)
    wins_last_6 = Column(Integer, default=0)
    draws_last_6 = Column(Integer, default=0)
    losses_last_6 = Column(Integer, default=0)
    avg_goals_for_last_6 = Column(Float, default=0)
    avg_goals_against_last_6 = Column(Float, default=0)
    avg_xg_last_6 = Column(Float, default=0)
    avg_possession_last_6 = Column(Float, default=0)
    
    # Home/Away splits
    home_wins = Column(Integer, default=0)
    home_draws = Column(Integer, default=0)
    home_losses = Column(Integer, default=0)
    away_wins = Column(Integer, default=0)
    away_draws = Column(Integer, default=0)
    away_losses = Column(Integer, default=0)
    
    # Overall season stats
    goals_for = Column(Integer, default=0)
    goals_against = Column(Integer, default=0)
    goal_difference = Column(Integer, default=0)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="stats")
    
    def __repr__(self):
        return f"<TeamStats {self.team.name} {self.season}>"


class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    model_name = Column(String(50), nullable=False)  # logistic_regression, xgboost, poisson, etc.
    
    # Predicted probabilities
    home_win_prob = Column(Float, nullable=False)
    draw_prob = Column(Float, nullable=False)
    away_win_prob = Column(Float, nullable=False)
    
    # Confidence
    confidence_score = Column(Float)  # 0-1
    confidence_level = Column(String(20))  # low, medium, high
    
    # Feature importance/explanation
    feature_importance = Column(JSON)  # Store top features influencing prediction
    
    predicted_outcome = Column(String(10))  # home, draw, away
    actual_outcome = Column(String(10))  # Set after match is played
    is_correct = Column(Boolean)  # Set after match is played
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    match = relationship("Match", back_populates="predictions")
    
    def __repr__(self):
        return f"<Prediction {self.model_name} for Match {self.match_id}>"


class Bet(Base):
    __tablename__ = "bets"
    
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.id"))
    
    # Bet details
    outcome = Column(String(10), nullable=False)  # home, draw, away
    stake = Column(Float, nullable=False)
    bookmaker = Column(String(50), nullable=False)
    odds = Column(Float, nullable=False)
    
    # Expected value calculation
    implied_probability = Column(Float)
    model_probability = Column(Float)
    expected_value = Column(Float)  # (model_prob * odds) - 1
    roi = Column(Float)  # (odds - 1) / stake if model_prob > implied_prob
    
    # Result
    result = Column(String(20))  # won, lost, void, pending
    profit_loss = Column(Float)  # Set after match result
    
    placed_at = Column(DateTime, default=datetime.utcnow)
    settled_at = Column(DateTime)
    
    def __repr__(self):
        return f"<Bet {self.outcome} on Match {self.match_id}>"


class BettingLog(Base):
    __tablename__ = "betting_logs"
    
    id = Column(Integer, primary_key=True)
    
    # Daily snapshot
    date = Column(DateTime, default=datetime.utcnow)
    
    # Bankroll tracking
    starting_bankroll = Column(Float)
    ending_bankroll = Column(Float)
    daily_profit_loss = Column(Float)
    cumulative_profit_loss = Column(Float)
    roi = Column(Float)  # Return on investment percentage
    
    # Betting activity
    bets_placed = Column(Integer, default=0)
    bets_won = Column(Integer, default=0)
    bets_lost = Column(Integer, default=0)
    win_rate = Column(Float)  # wins / total bets
    
    # Value metrics
    avg_ev = Column(Float)  # Average expected value of placed bets
    total_ev = Column(Float)  # Sum of expected values
    
    notes = Column(String(500))


class UserPrediction(Base):
    """User-specific predictions with their own models"""
    __tablename__ = "user_predictions"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    
    # Prediction data
    prediction = Column(String(10))  # home, draw, away
    confidence = Column(Float)
    odds_home = Column(Float)
    odds_draw = Column(Float)
    odds_away = Column(Float)
    
    # Status
    actual_result = Column(String(10))  # Set after match
    is_correct = Column(Boolean)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    settled_at = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="predictions")
    match = relationship("Match")
    
    def __repr__(self):
        return f"<UserPrediction User {self.user_id} Match {self.match_id}>"


class UserBet(Base):
    """User-placed bets with tracking"""
    __tablename__ = "user_bets"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    user_prediction_id = Column(Integer, ForeignKey("user_predictions.id"))
    
    # Bet details
    outcome = Column(String(10), nullable=False)  # home, draw, away
    stake = Column(Float, nullable=False)
    odds = Column(Float, nullable=False)
    bookmaker = Column(String(50))
    
    # Status and result
    status = Column(String(20), default="pending")  # pending, won, lost, void
    result_outcome = Column(String(10))
    profit_loss = Column(Float)
    roi_percent = Column(Float)
    
    placed_at = Column(DateTime, default=datetime.utcnow)
    settled_at = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="bets")
    match = relationship("Match")
    
    def __repr__(self):
        return f"<UserBet User {self.user_id} Match {self.match_id} {self.outcome}>"
    
    def __repr__(self):
        return f"<BettingLog {self.date.date()}>"


# Create engine and session
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Create all tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
