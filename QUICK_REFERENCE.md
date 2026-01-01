# BetOnMe Quick Reference

## Project Overview

**BetOnMe** is a machine learning-powered betting prediction system for Premier League matches. It:

1. **Collects** historical match data, team statistics, and betting odds
2. **Engineers** predictive features from team form, xG, possession, injuries
3. **Trains** multiple ML models (Logistic Regression, XGBoost, Poisson)
4. **Predicts** match outcomes with confidence scores
5. **Compares** model probabilities with bookmaker odds
6. **Identifies** value bets (where model probability > implied probability)
7. **Manages** bankroll using Kelly Criterion
8. **Backtests** strategy on historical seasons
9. **Tracks** all predictions, bets, and outcomes
10. **Serves** REST API for integration

## Key Constraints

- ✅ No hallucinated data - uses real football statistics
- ✅ Real odds from bookmakers (to be integrated)
- ✅ Complete logging and audit trail
- ✅ Backtesting on historical seasons
- ✅ Risk management with Kelly Criterion
- ✅ Confidence scoring for recommendations

## Directory Structure

```
BetOnMe/
├── README.md                 # Overview
├── SETUP.md                  # Installation guide
├── DEVELOPMENT.md            # Developer guide
├── requirements.txt          # Python dependencies
├── main.py                   # Entry point
├── .env.example              # Config template
├── .gitignore                # Git ignore rules
│
├── config/                   # Configuration
│   └── settings.py           # All settings
│
├── src/                      # Source code
│   ├── data_collection/      # Fetch data from APIs
│   │   └── collector.py
│   ├── database/             # Database models
│   │   └── models.py
│   ├── features/             # Feature engineering
│   │   └── engineer.py
│   ├── models/               # ML models
│   │   └── predictor.py
│   ├── odds/                 # Odds processing
│   │   └── processor.py
│   ├── betting/              # Betting strategy
│   │   └── strategy.py
│   ├── backtesting/          # Backtesting
│   │   └── backtest.py
│   ├── logging/              # Logging
│   │   └── tracker.py
│   └── api/                  # REST API
│       └── app.py
│
├── data/                     # Data storage
│   ├── raw/                  # From APIs
│   ├── processed/            # Cleaned
│   └── predictions/          # Model outputs
│
├── logs/                     # Application logs
│
├── tests/                    # Unit tests
│   └── test_system.py
│
└── notebooks/                # Jupyter notebooks (future)
```

## Quick Commands

```bash
# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

# Initialize database
python -c "from src.database.models import init_db; init_db()"

# Run API
python main.py

# Run tests
pytest tests/ -v

# Run prediction pipeline
python -c "from main import run_prediction_pipeline; run_prediction_pipeline()"

# Run backtest
python -c "from main import run_backtest; run_backtest(season='2023')"
```

## Key Concepts

### Expected Value (EV)
```
EV = (Model Probability × Odds) - 1

If EV > 0, the bet is profitable over time
If Model Prob > Bookmaker Prob, there's potential value
```

### Kelly Criterion
```
f = (p × b - q) / b

Where:
- f = fraction of bankroll to bet
- p = probability of winning
- b = odds - 1
- q = 1 - p

We use f/4 (quarter Kelly) for safety
```

### Match Outcome Labels
```
0 = Away Win
1 = Draw
2 = Home Win
```

### Confidence Thresholds
```
< 0.55 = Low confidence
0.55-0.70 = Medium confidence
> 0.70 = High confidence
```

## ML Models

| Model | Pros | Cons |
|-------|------|------|
| **Logistic Regression** | Fast, interpretable | Lower accuracy |
| **XGBoost** | High accuracy, feature importance | Black box, slower |
| **Poisson** | Goal-based, probabilistic | Requires xG data |
| **Ensemble** | Combines strengths | Slower than individual models |

## Data Sources

### Required
- **football-data.co.uk** - Match results, basic stats
  - Get API key: https://www.football-data.org/

### Optional
- **Understat.com** - Advanced xG data
- **FBRef.com** - Detailed player/team stats
- **Betfair API** - Live odds
- **Pinnacle Sports API** - Historical odds

## Features Engineered

### Per Team
- **Form**: Wins, draws, losses, points, goals
- **Home/Away**: Performance splits
- **xG**: Expected goals for/against
- **H2H**: Head-to-head records

### Match-Level
- Form difference
- Goal difference
- xG difference
- Home advantage factor

## API Endpoints

```
GET  /health                          # Health check
GET  /api/v1/matches/upcoming         # Upcoming matches
GET  /api/v1/predictions/<match_id>   # Match predictions
GET  /api/v1/bets/value               # Value bet opportunities
POST /api/v1/bets/place               # Place a bet
GET  /api/v1/history/predictions      # Prediction history
GET  /api/v1/history/bets             # Bet history
GET  /api/v1/stats/performance        # Performance stats
GET  /api/v1/models                   # Available models
```

## Backtesting Metrics

```
ROI = (Final Bankroll - Initial Bankroll) / Initial Bankroll
Win Rate = Wins / (Wins + Losses)
Sharpe Ratio = Mean Return / Std Dev (higher = better risk-adjusted returns)
Max Drawdown = Largest peak-to-trough decline
```

## Common Workflows

### 1. Setup and Run Predictions
```python
from main import setup_system, run_prediction_pipeline
system = setup_system()
features = run_prediction_pipeline()
```

### 2. Train Models
```python
from src.models.predictor import ModelTrainer
models = ModelTrainer.train_models(X_train, y_train, X_test, y_test)
```

### 3. Make Predictions
```python
proba = models["xgboost"].predict_proba(X_new)
home_win_prob, draw_prob, away_win_prob = proba[0]
```

### 4. Find Value Bets
```python
from src.odds.processor import OddsComparator
value_bets = OddsComparator.find_value_bets(matches, min_ev=0.05)
ranked = OddsComparator.rank_bets(value_bets)
```

### 5. Place Bets
```python
from src.betting.strategy import BettingStrategy
strategy = BettingStrategy(bankroll=1000)
bet = strategy.place_bet("match_1", "home_win", 0.60, 0.50, 2.0)
```

### 6. Run Backtest
```python
from src.backtesting.backtest import Backtester
backtester = Backtester(1000)
report = backtester.run_backtest(matches, predictions, odds_data)
```

## Troubleshooting

### Import Errors
```python
# Make sure you're in project root
import sys
sys.path.insert(0, '.')
```

### Database Errors
```bash
# Reset database
rm betonme.db
python -c "from src.database.models import init_db; init_db()"
```

### Missing Data
- Check API key in `.env`
- Verify API rate limits
- Check internet connection

### Model Issues
- Ensure X, y have matching lengths
- Check for NaN values
- Verify feature scaling if needed

## Best Practices

1. **Always backtest** before deploying strategy
2. **Use fractional Kelly** (not full Kelly) for safety
3. **Monitor predictions** against actual outcomes
4. **Track metrics** religiously
5. **Diversify bets** across multiple matches
6. **Respect bankroll management** rules
7. **Update models** regularly with new data
8. **Log everything** for audit trails

## Legal Disclaimer

⚠️ **Gambling Disclaimer**: Betting involves risk of loss. This system is for research and educational purposes only. Always:
- Gamble responsibly
- Never bet more than you can afford to lose
- Check local gambling laws
- Verify odds accuracy before placing bets
- Consider consulting professional odds analysts

## Support & Resources

- **Documentation**: See README.md, SETUP.md, DEVELOPMENT.md
- **Tests**: `pytest tests/ -v`
- **Logs**: Check `logs/` directory
- **API Docs**: Run server and visit `/api/v1/`

## Version Info

- **Python**: 3.8+
- **Main Dependencies**: scikit-learn, xgboost, pandas, flask, sqlalchemy
- **Database**: SQLite (default) or PostgreSQL

---

**Last Updated**: December 2024
