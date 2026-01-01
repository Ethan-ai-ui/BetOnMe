# Installation and Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## Installation

### 1. Clone the repository
```bash
cd BetOnMe
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up configuration
```bash
cp .env.example .env
# Edit .env file with your API keys and settings
```

### 5. Initialize database
```bash
python -c "from src.database.models import init_db; init_db()"
```

## Quick Start

### Run the API server
```bash
python main.py
# API will be available at http://localhost:5000
```

### Run predictions for upcoming matches
```bash
python -c "from main import run_prediction_pipeline; run_prediction_pipeline()"
```

### Run backtesting
```bash
python -c "from main import run_backtest; run_backtest(season='2023')"
```

## API Endpoints

### Health Check
- `GET /health` - System health status

### Matches
- `GET /api/v1/matches/upcoming` - Get upcoming matches with predictions
  - Query params: `days_ahead=7`, `min_confidence=0.5`

### Predictions
- `GET /api/v1/predictions/<match_id>` - Get predictions for a specific match

### Bets
- `GET /api/v1/bets/value` - Get identified value bets
  - Query params: `min_ev=0.05`, `sort_by=ev`
- `POST /api/v1/bets/place` - Place a bet
  - Body: `{match_id, outcome, stake, odds}`

### History
- `GET /api/v1/history/predictions` - Get prediction history
- `GET /api/v1/history/bets` - Get betting history

### Statistics
- `GET /api/v1/stats/performance` - Get performance statistics

### Models
- `GET /api/v1/models` - Get available models

## Configuration

Edit `config/settings.py` to customize:

- Database URL
- Form window (recent matches for form calculation)
- xG window (matches for xG averaging)
- Model parameters
- Confidence thresholds
- Betting parameters

## Data Sources

### Primary Data
- **football-data.co.uk** - Match results and basic stats
  - API: https://www.football-data.org/
  - Requires: API key in `.env`

### Optional Extensions
- **Understat.com** - Advanced xG and team stats
- **FBRef.com** - Team and player statistics  
- **Betfair API** - Live odds and betting
- **Pinnacle Sports API** - Historical odds

## Feature Engineering

The system creates features from:

1. **Form Metrics** (last 6 matches)
   - Wins, draws, losses
   - Average goals for/against
   - Points per game

2. **Home/Away Splits**
   - Home win rate
   - Away goal differential
   - Home advantage metrics

3. **xG Statistics**
   - Expected goals for/against
   - xG difference

4. **Head-to-Head**
   - Historical matchups
   - H2H goal averages

5. **Relative Differences**
   - Form difference
   - Goal difference
   - xG difference

## Models

### 1. Logistic Regression
- Interpretable
- Fast training and prediction
- Good baseline

### 2. XGBoost
- High accuracy
- Feature importance extraction
- Handles non-linear relationships

### 3. Poisson
- Goal-based modeling
- Probabilistic scoreline generation
- Useful for over/under bets

### 4. Ensemble
- Combines all models
- Voting/averaging mechanism
- Most robust

## Backtesting

Run backtests to evaluate strategy on historical data:

```python
from src.backtesting.backtest import Backtester

backtester = Backtester(initial_bankroll=1000)
report = backtester.run_backtest(matches, predictions, odds_data)

# Key metrics
print(f"ROI: {report['roi_percent']:.2f}%")
print(f"Win Rate: {report['win_rate']:.2%}")
print(f"Sharpe Ratio: {report['sharpe_ratio']:.2f}")
```

## Betting Strategy

The system uses Kelly Criterion (modified) to determine bet sizing:

- Fractional Kelly (1/4 Kelly) for safety
- Adjusted by confidence level
- Minimum EV threshold (default: 5%)
- Bankroll management

## Logging

All predictions, bets, and outcomes are logged to:
- `logs/predictions.jsonl` - Structured logs
- `logs/betonme.log` - Application logs

## Testing

Run unit tests:
```bash
pytest tests/ -v
```

## Troubleshooting

### Database Issues
```bash
# Reset database
rm betonme.db
python -c "from src.database.models import init_db; init_db()"
```

### API Issues
- Check logs: `cat logs/betonme.log`
- Verify config in `.env`
- Ensure all dependencies installed: `pip install -r requirements.txt`

### Data Issues
- Verify API key in `.env`
- Check API rate limits
- Ensure internet connection

## Next Steps

1. **Get API Keys**
   - football-data.co.uk API key
   - Optional: Betfair/Pinnacle API access

2. **Download Historical Data**
   - Run data collection for past seasons
   - Build feature dataset

3. **Train Models**
   - Run model training pipeline
   - Evaluate on test set

4. **Run Backtests**
   - Validate strategy on historical data
   - Optimize parameters

5. **Deploy to Production**
   - Set up scheduled predictions
   - Monitor performance
   - Place live bets (with caution)

## Legal Notice

Betting involves risk. This system is for research and educational purposes. Always gamble responsibly and never bet more than you can afford to lose.
