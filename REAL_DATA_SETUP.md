# 🚀 Real Data Integration Guide

## Phase 1: Get API Key (5 minutes)

### Step 1: Sign Up for Football Data API

1. Go to: https://www.football-data.org/
2. Click "Register" (top right)
3. Fill in:
   - Email: your@email.com
   - Password: strong_password
   - First/Last Name
4. Verify your email
5. Login and go to Dashboard
6. Copy your **API Token** (you'll see it in a box)

### Step 2: Add to .env File

1. Open `.env` in your BetOnMe folder (create if missing)
2. Add this line:
   ```
   FOOTBALL_DATA_API_KEY=your_api_token_here
   ```
   Replace `your_api_token_here` with your actual token

3. Save the file

### Step 3: Test the Connection

Run this command in PowerShell:
```powershell
cd C:\Users\Prithak Koirala\Documents\BetOnMe
.\venv\Scripts\python -c "
import os
from dotenv import load_dotenv
load_dotenv()
key = os.getenv('FOOTBALL_DATA_API_KEY')
if key:
    print(f'✓ API Key loaded: {key[:10]}...')
else:
    print('✗ API Key not found in .env')
"
```

Expected output: `✓ API Key loaded: your_key_here...`

---

## Phase 2: Download Real Data (10 minutes)

This fetches 3 seasons of Premier League data (~1000 matches)

### Step 1: Run Data Collection

```powershell
cd C:\Users\Prithak Koirala\Documents\BetOnMe
.\venv\Scripts\python -c "
from src.data_collection.collector import FootballDataCollector
from src.database.models import init_db, session, Team, Match

# Initialize database
init_db()

# Create collector
collector = FootballDataCollector()

# Fetch teams
print('Fetching teams...')
teams = collector.get_teams()
print(f'Found {len(teams)} teams')

# Fetch matches for 3 seasons
for season in [2023, 2024, 2025]:
    print(f'Fetching {season} season...')
    matches = collector.get_matches(season)
    if matches:
        print(f'  Downloaded {len(matches)} matches')

print('✓ Data download complete!')
"
```

This will:
- Fetch all Premier League teams
- Download matches from 3 seasons
- Store in SQLite database

**Time:** 30-60 seconds

---

## Phase 3: Verify Data in Database (2 minutes)

```powershell
.\venv\Scripts\python -c "
from src.database.models import session, Match, Team

# Count matches
match_count = session.query(Match).count()
team_count = session.query(Team).count()

print(f'Total matches in DB: {match_count}')
print(f'Total teams in DB: {team_count}')

# Show sample
matches = session.query(Match).limit(3).all()
for m in matches:
    print(f'  {m.home_team} vs {m.away_team} ({m.match_date})')
"
```

Expected output:
```
Total matches in DB: 950
Total teams in DB: 20
  Manchester United vs Liverpool (2023-08-12)
  ...
```

---

## Phase 4: Engineer Features (5 minutes)

Run feature engineering on all matches:

```powershell
.\venv\Scripts\python -c "
from src.features.engineer import FeatureEngineer
from src.database.models import session, Match

print('Engineering features on real data...')
engineer = FeatureEngineer()

# Get all matches
matches = session.query(Match).filter(Match.status == 'finished').all()

# Engineer features
dataset = engineer.create_dataset(matches)

print(f'✓ Created dataset with {len(dataset)} records')
print(f'  Features: {list(dataset.columns)}')
print(f'  Data shape: {dataset.shape}')
"
```

---

## Phase 5: Train Models (15 minutes)

Train on real historical data:

```powershell
.\venv\Scripts\python -c "
from src.features.engineer import FeatureEngineer
from src.models.predictor import ModelTrainer
from src.database.models import session, Match
import pandas as pd

print('Preparing training data...')
engineer = FeatureEngineer()
matches = session.query(Match).filter(Match.status == 'finished').all()
dataset = engineer.create_dataset(matches)

# Split data
from sklearn.model_selection import train_test_split
X = dataset.drop('result', axis=1)
y = dataset['result']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f'Training set: {X_train.shape[0]} matches')
print(f'Test set: {X_test.shape[0]} matches')

# Train models
print('\nTraining models...')
trainer = ModelTrainer()
models = trainer.train_all_models(X_train, y_train, X_test, y_test)

print('✓ Models trained successfully!')
for name, metrics in models.items():
    print(f'  {name}: Accuracy={metrics[\"accuracy\"]:.2%}')
"
```

---

## Expected Results After Setup

✅ **Database**: 950+ real matches, 20 teams
✅ **Features**: 20+ engineered features per match
✅ **Models**: Trained with >55% accuracy
✅ **Ready for**: Live predictions on upcoming fixtures

---

## Troubleshooting

**Problem: "API Key not found"**
- Check .env file exists in BetOnMe folder
- Check formatting: `FOOTBALL_DATA_API_KEY=your_key`
- No spaces around `=`

**Problem: "Connection refused"**
- API might be down (rare)
- Check internet connection
- Try again in a few seconds

**Problem: "No matches downloaded"**
- Wrong API key
- API limit reached (100/day for free tier)
- Check season parameter is valid (2020-2025)

**Problem: "Import error sklearn"**
- Install: `pip install scikit-learn`

---

## Next Steps After Setup

1. ✅ Real data is in database
2. ✅ Models are trained
3. Now: Update Flask API to use real data instead of dummy
4. Then: Connect frontend to live API
5. Finally: Deploy to production

See: `LIVE_API_INTEGRATION.md` for next phase
