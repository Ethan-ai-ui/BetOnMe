# Development Guide

## Architecture Overview

```
BetOnMe System Architecture
│
├── Data Collection Layer
│   ├── Football Data API
│   ├── Odds Scraping
│   └── Data Cleaning
│
├── Feature Engineering Layer
│   ├── Form Metrics
│   ├── xG Statistics
│   ├── Home/Away Splits
│   └── Head-to-Head Analysis
│
├── ML Models Layer
│   ├── Logistic Regression
│   ├── XGBoost
│   ├── Poisson
│   └── Ensemble
│
├── Prediction Layer
│   ├── Match Outcome Probabilities
│   ├── Confidence Scores
│   └── Feature Importance
│
├── Odds & Betting Layer
│   ├── Odds Conversion
│   ├── Implied Probability
│   ├── Value Detection
│   └── Kelly Criterion
│
├── Backtesting Layer
│   ├── Historical Simulation
│   ├── ROI Calculation
│   ├── Risk Metrics
│   └── Performance Analysis
│
├── Database Layer
│   ├── Matches
│   ├── Teams
│   ├── Predictions
│   ├── Odds
│   └── Bets
│
├── Logging & Tracking
│   ├── Prediction Logs
│   ├── Bet Tracking
│   └── Performance Metrics
│
└── API Layer
    ├── REST Endpoints
    ├── WebSocket (future)
    └── Dashboard (future)
```

## Module Structure

### `src/data_collection/`
Handles fetching and cleaning data from various sources.

**Key Files:**
- `collector.py` - Data collection from APIs

**Key Classes:**
- `FootballDataCollector` - Fetches from football-data.co.uk API
- `OddsCollector` - Fetches odds from bookmakers
- `MatchDataProcessor` - Processes and cleans raw data

**Usage:**
```python
from src.data_collection.collector import FootballDataCollector

collector = FootballDataCollector(api_key="your_key")
teams = collector.get_teams()
matches = collector.get_matches(season="2024")
upcoming = collector.get_upcoming_matches(days_ahead=7)
```

### `src/database/`
Database models and ORM setup using SQLAlchemy.

**Key Files:**
- `models.py` - SQLAlchemy models

**Key Models:**
- `Team` - Team information
- `Match` - Match results and statistics
- `Odds` - Historical odds from bookmakers
- `TeamStats` - Aggregated team statistics
- `Prediction` - Model predictions
- `Bet` - Placed bets
- `BettingLog` - Daily betting statistics

**Usage:**
```python
from src.database.models import Team, Match, init_db

init_db()  # Initialize database

from src.database.models import SessionLocal
db = SessionLocal()
teams = db.query(Team).all()
```

### `src/features/`
Feature engineering for machine learning.

**Key Files:**
- `engineer.py` - Feature creation

**Key Classes:**
- `FeatureEngineer` - Creates features for ML models

**Features Created:**
- Form metrics (wins, draws, losses, points)
- xG statistics (expected goals)
- Home/away performance splits
- Head-to-head records
- Relative differences

**Usage:**
```python
from src.features.engineer import FeatureEngineer

engineer = FeatureEngineer()
features = engineer.create_match_features("Arsenal", "Chelsea", historical_matches)
X, y = engineer.create_dataset(all_matches, team_names)
```

### `src/models/`
Machine learning models for match prediction.

**Key Files:**
- `predictor.py` - Model implementations

**Key Classes:**
- `LogisticRegressionModel` - Simple and interpretable
- `XGBoostModel` - High accuracy gradient boosting
- `PoissonModel` - Goal-based probabilistic model
- `EnsembleModel` - Combines multiple models
- `ModelTrainer` - Training pipeline

**Usage:**
```python
from src.models.predictor import ModelTrainer, XGBoostModel

models = ModelTrainer.train_models(X_train, y_train, X_test, y_test)
proba = models["xgboost"].predict_proba(X_new)
```

**Output:**
- Probabilities: [P(away win), P(draw), P(home win)]
- Confidence scores
- Feature importance

### `src/odds/`
Odds processing and value detection.

**Key Files:**
- `processor.py` - Odds conversion and comparison

**Key Classes:**
- `OddsConverter` - Convert between odds formats and probabilities
- `OddsMargin` - Calculate and remove bookmaker margin
- `OddsComparator` - Find value bets

**Usage:**
```python
from src.odds.processor import OddsConverter, OddsComparator

prob = OddsConverter.decimal_to_probability(2.5)  # Convert odds to probability
odds = OddsConverter.probability_to_decimal(0.4)  # Convert probability to odds

value_bets = OddsComparator.find_value_bets(matches, min_ev=0.05)
ranked_bets = OddsComparator.rank_bets(value_bets, sort_by="expected_value")
```

### `src/betting/`
Betting strategy and value detection.

**Key Files:**
- `strategy.py` - Betting strategy implementation

**Key Classes:**
- `BettingStrategy` - Manages bets and bankroll
- `BetRanker` - Ranks bets by various criteria

**Kelly Criterion:**
- Uses fractional Kelly (1/4) for safety
- Adjusts bet size by confidence
- Respects min/max bet limits

**Usage:**
```python
from src.betting.strategy import BettingStrategy

strategy = BettingStrategy(bankroll=1000, min_ev=0.05)
bet = strategy.place_bet("match_1", "home_win", 0.60, 0.50, 2.0)
profit = strategy.settle_bet("match_1", "home_win")
stats = strategy.get_statistics()
```

### `src/backtesting/`
Backtesting framework for strategy evaluation.

**Key Files:**
- `backtest.py` - Backtesting engine

**Key Classes:**
- `Backtester` - Runs backtests on historical data
- `BacktestAnalyzer` - Analyzes backtest results

**Metrics:**
- ROI (Return on Investment)
- Win rate
- Sharpe ratio
- Maximum drawdown
- Average odds
- Average EV

**Usage:**
```python
from src.backtesting.backtest import Backtester

backtester = Backtester(initial_bankroll=1000)
report = backtester.run_backtest(matches, predictions, odds_data)
print(f"ROI: {report['roi_percent']:.2f}%")
```

### `src/logging/`
Structured logging and prediction tracking.

**Key Files:**
- `tracker.py` - Logging and tracking

**Key Classes:**
- `PredictionTracker` - Logs predictions and outcomes

**Logged Events:**
- Predictions (with probabilities)
- Match outcomes
- Bets placed
- Bet settlements
- Performance metrics

**Usage:**
```python
from src.logging.tracker import PredictionTracker, setup_logging

logger = setup_logging("app")
tracker = PredictionTracker()

tracker.log_prediction("match_1", "Arsenal", "Chelsea", probs)
tracker.log_outcome("match_1", "Arsenal", "Chelsea", "home_win", 2, 1)
tracker.log_bet("bet_1", "match_1", "home_win", 100, 2.0, 0.2)
```

### `src/api/`
REST API for system interaction.

**Key Files:**
- `app.py` - Flask application

**Endpoints:**
- `GET /health` - Health check
- `GET /api/v1/matches/upcoming` - Upcoming matches
- `GET /api/v1/predictions/<match_id>` - Match predictions
- `GET /api/v1/bets/value` - Value bets
- `POST /api/v1/bets/place` - Place bet
- `GET /api/v1/history/*` - Historical data
- `GET /api/v1/stats/*` - Statistics

## Development Workflow

### 1. Adding a New Data Source

```python
# 1. Create collector class in src/data_collection/
class MyDataCollector:
    def fetch_data(self):
        # Implement fetching logic
        pass

# 2. Integrate with main system
# 3. Add tests in tests/

# 4. Update documentation
```

### 2. Adding a New Model

```python
# 1. Create model class in src/models/
class MyModel(BaseModel):
    def fit(self, X, y):
        pass
    
    def predict_proba(self, X):
        pass

# 2. Add to ModelTrainer
# 3. Test and benchmark
# 4. Add to ensemble
```

### 3. Creating New Features

```python
# 1. Add feature calculation in src/features/
def calculate_my_feature(self, ...):
    pass

# 2. Integrate into create_match_features()
# 3. Test correlations with targets
# 4. Update documentation
```

## Testing Strategy

### Unit Tests
- Test individual components in isolation
- Mock external dependencies (APIs, database)
- Located in `tests/`

### Integration Tests
- Test interactions between modules
- Use real database (test database)
- Test full prediction pipeline

### Backtesting
- Historical simulation
- Validates strategy performance
- Identifies overfitting

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src/

# Run specific test
pytest tests/test_system.py::TestModels::test_xgboost -v
```

## Performance Optimization

### Data Processing
- Use vectorized operations (numpy/pandas)
- Cache computed features
- Batch process matches

### Model Training
- Use parallel processing
- Implement early stopping
- Use cross-validation

### API
- Implement caching
- Use database indices
- Pagination for large result sets

## Debugging

### Enable Debug Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check Logs
```bash
tail -f logs/betonme.log
cat logs/predictions.jsonl | jq '.' | less
```

### Database Inspection
```python
from src.database.models import SessionLocal
db = SessionLocal()
matches = db.query(Match).all()
for match in matches:
    print(f"{match.home_team.name} vs {match.away_team.name}: {match.home_goals}-{match.away_goals}")
```

## Future Enhancements

1. **Real-time Odds Streaming**
   - WebSocket integration
   - Live odd changes

2. **Advanced Features**
   - Player-level statistics
   - Injury/suspension tracking
   - Weather data

3. **Deep Learning Models**
   - LSTM for time series
   - Neural networks

4. **Live Betting**
   - In-game predictions
   - Live odds integration

5. **Dashboard**
   - Web UI for predictions
   - Performance visualization
   - Bet tracking

6. **Risk Management**
   - Portfolio approach
   - Risk limits
   - Hedge strategies

## Contributing

Follow these guidelines:
1. Write tests for new features
2. Update documentation
3. Follow existing code style
4. Use type hints
5. Add docstrings
