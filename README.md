# BetOnMe - Premier League Betting Prediction System

A comprehensive machine learning system for identifying value bets in Premier League matches by comparing model predictions with bookmaker odds.

## Architecture

```
BetOnMe/
├── data/                    # Data storage
│   ├── raw/                 # Raw data from APIs
│   ├── processed/           # Cleaned data
│   └── predictions/         # Model predictions
├── src/
│   ├── data_collection/     # Scrape odds, match data, stats
│   ├── database/            # Database models and migrations
│   ├── features/            # Feature engineering
│   ├── models/              # ML models (logistic regression, XGBoost, Poisson)
│   ├── backtesting/         # Backtesting framework
│   ├── prediction/          # Make predictions on upcoming matches
│   ├── odds/                # Odds scraping and probability conversion
│   ├── betting/             # Value bet identification and ranking
│   ├── logging/             # Logging and tracking
│   └── api/                 # REST API
├── notebooks/               # Jupyter notebooks for EDA and analysis
├── tests/                   # Unit and integration tests
├── config/                  # Configuration files
├── requirements.txt         # Python dependencies
└── main.py                  # Entry point
```

## Features

- **Data Collection**: Real Premier League match data, team statistics, historical odds
- **ML Models**: Logistic Regression, XGBoost, Poisson goal models
- **Feature Engineering**: Form, xG, possession, home advantage, injuries
- **Backtesting**: Validate on historical seasons with ROI tracking
- **Value Betting**: Identify +EV (expected value) bets
- **Odds Integration**: Support multiple bookmakers
- **Logging & Tracking**: Full audit trail of predictions and outcomes
- **Web UI**: Dashboard for viewing predictions and recommendations

## Data Sources

- **Match Data**: football-data.co.uk, ESPN API, or web scraping
- **Odds**: pinnacle, betfair, or other bookmakers
- **Team Stats**: understat.com, fbref.com for xG, possession, etc.

## Quick Start

```bash
pip install -r requirements.txt
python main.py
```

## Development Status

🏗️ In Development
