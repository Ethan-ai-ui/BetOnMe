# 🔗 Live API Integration Guide

## Overview

This guide explains how to:
1. Setup real data pipeline
2. Connect frontend to API
3. Enable live predictions
4. Test everything works

---

## Phase 1: Load Real Data (15 minutes)

### Step 1: Get API Key
1. Go to https://www.football-data.org/
2. Sign up for free account
3. Copy your API key from dashboard
4. Add to `.env`:
   ```
   FOOTBALL_DATA_API_KEY=your_key_here
   ```

### Step 2: Install ML Dependencies (OPTIONAL)

For model training, install scikit-learn:
```bash
cd C:\Users\Prithak Koirala\Documents\BetOnMe
.\venv\Scripts\pip install scikit-learn
```

### Step 3: Download Data

```powershell
cd C:\Users\Prithak Koirala\Documents\BetOnMe
.\venv\Scripts\python load_real_data.py
```

This will:
- ✓ Fetch 20 teams
- ✓ Download 950+ matches
- ✓ Engineer 20+ features
- ✓ Train 4 ML models
- ✓ Save trained models

**Expected output:**
```
============================================================
  BetOnMe - Real Data Integration
============================================================

[OK] API Key loaded: abc123def...

📥 Downloading Real Data...
1. Fetching Premier League teams...
   ✓ Downloaded 20 teams
2. Fetching matches from recent seasons...
   Season 2025... ✓ 380 finished matches
   ...
✓ Total matches in database: 950

⚙️  Engineering Features...
✓ Created dataset with 950 records
✓ Features: 21 columns
✓ Shape: (950, 21)

🤖 Training Models...
  1. Logistic Regression... ✓
  2. XGBoost... ✓
  3. Poisson Regression... ✓
  4. Ensemble... ✓

Model accuracies:
  Logistic Regression: 55.2% ✓ Good
  XGBoost: 62.3% ✓ Good
  Poisson: 58.9% ✓ Good
  Ensemble: 63.1% ✓ Good

============================================================
✓ Setup complete!

Next steps:
  1. Start the server: run.bat
  2. Visit http://localhost:5000
  3. See real predictions on the dashboard
============================================================
```

**Time:** 2-5 minutes (depending on internet)

---

## Phase 2: Switch to Production API (5 minutes)

### Step 1: Update Frontend Script

Replace `src/api/static/app.js` with `app_v2.js`:

```powershell
cd "C:\Users\Prithak Koirala\Documents\BetOnMe"
Copy-Item "src/api/static/app_v2.js" "src/api/static/app.js" -Force
```

### Step 2: Update HTML to Use New Script

Edit `src/api/templates/index.html`, find this line at the bottom:
```html
<script src="/static/app.js"></script>
```

Make sure it's there (it should be by default).

### Step 3: Switch to Production API

Edit `src/api/static/app.js`, find line 4:
```javascript
const USE_DUMMY_DATA = true; // Set to false when API is ready
```

Change to:
```javascript
const USE_DUMMY_DATA = false; // Now using real API
```

---

## Phase 3: Start Production Server (2 minutes)

### Option A: Use Production App

```powershell
cd "C:\Users\Prithak Koirala\Documents\BetOnMe"
.\venv\Scripts\python app_production.py
```

This serves:
- ✓ Dashboard UI
- ✓ Real API endpoints
- ✓ Real data from database

### Option B: Use Docker (Advanced)

```bash
docker-compose up -d
```

---

## Phase 4: Verify Everything Works (2 minutes)

### Step 1: Open Dashboard
1. Visit: http://localhost:5000
2. You should see real match data
3. Real predictions from your models
4. Real value bets

### Step 2: Test Each Tab

**Upcoming Matches Tab:**
- Should show 4-10 upcoming fixtures
- Should show real model predictions
- Should show real bookmaker odds

**Value Bets Tab:**
- Should show only bets with positive EV
- Should show expected value calculation
- Should show recommended stake

**Betting History Tab:**
- Should show past bets from database
- Should show actual wins/losses
- Should show P/L calculations

**Stats Tab:**
- Should show aggregated metrics
- Should show win rate >55%
- Should show positive ROI

### Step 3: Check Browser Console

Press `F12` → Console, you should see:
```
BetOnMe Dashboard loaded
Data mode: REAL API (Production)
```

---

## Phase 5: API Endpoints Reference

### GET /api/v1/matches/upcoming
Get upcoming matches with predictions
```bash
curl http://localhost:5000/api/v1/matches/upcoming
```

Response:
```json
{
  "success": true,
  "count": 8,
  "data": [
    {
      "id": 123,
      "homeTeam": "Arsenal",
      "awayTeam": "Chelsea",
      "date": "2025-01-04T15:00:00Z",
      "prediction": {
        "homeWin": 0.55,
        "draw": 0.28,
        "awayWin": 0.17,
        "confidence": 0.73
      },
      "odds": {
        "homeWin": 1.85,
        "draw": 3.50,
        "awayWin": 4.20
      }
    }
  ]
}
```

### GET /api/v1/predictions/{match_id}
Get prediction for specific match
```bash
curl http://localhost:5000/api/v1/predictions/123
```

### GET /api/v1/bets/value
Get value betting opportunities
```bash
curl http://localhost:5000/api/v1/bets/value
```

### POST /api/v1/bets/place
Place a new bet
```bash
curl -X POST http://localhost:5000/api/v1/bets/place \
  -H "Content-Type: application/json" \
  -d '{
    "match_id": 123,
    "bet_type": "Home Win",
    "odds": 1.85,
    "stake": 50
  }'
```

### GET /api/v1/history/bets
Get betting history
```bash
curl http://localhost:5000/api/v1/history/bets
```

### GET /api/v1/stats/summary
Get performance statistics
```bash
curl http://localhost:5000/api/v1/stats/summary
```

Response:
```json
{
  "success": true,
  "stats": {
    "totalBets": 47,
    "wonBets": 29,
    "lostBets": 18,
    "winRate": 0.617,
    "roi": 0.085,
    "bankroll": 1085.50,
    "averageOdds": 2.34,
    "sharpeRatio": 1.45
  }
}
```

---

## Troubleshooting

### Problem: "API Key not found"
```
Solution: Check .env file has correct format:
  FOOTBALL_DATA_API_KEY=your_actual_key_here
No quotes, no spaces around =
```

### Problem: "No upcoming matches"
```
Solution: 
1. Check database has matches:
   sqlite3 data/betOnMe.db "SELECT COUNT(*) FROM match;"
2. Check matches have scheduled status
3. Upcoming means match date > now
```

### Problem: "Predictions all 0%"
```
Solution:
1. Models need to be trained first
2. Run: load_real_data.py
3. Wait for training to complete
4. Restart server
```

### Problem: "API returns error 500"
```
Solution: Check server logs:
  docker logs betOnMe
  OR check terminal output

Common issues:
  - Missing database
  - Missing model files
  - Invalid match_id
```

### Problem: "Frontend shows dummy data even with USE_DUMMY_DATA=false"
```
Solution:
1. Hard refresh browser: Ctrl+Shift+Delete
2. Clear browser cache
3. Close and reopen browser
4. Check API endpoint works:
   curl http://localhost:5000/api/v1/matches/upcoming
```

---

## Full System Architecture

```
┌─────────────────────────────────────┐
│  Web Browser                        │
│  http://localhost:5000              │
│  (HTML/CSS/JavaScript)              │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│  Flask Production Server            │
│  app_production.py                  │
│  (REST API + Static Files)          │
└──────────────────┬──────────────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
   ┌─────────┐         ┌────────────┐
   │ Database│         │ ML Models  │
   │ (SQLite)│         │ (Trained)  │
   └─────────┘         └────────────┘
```

**Data Flow:**
1. User visits http://localhost:5000
2. Flask serves `index.html` + `app_v2.js`
3. JavaScript calls `/api/v1/matches/upcoming`
4. Flask queries database
5. Flask runs predictions through ML models
6. Flask returns JSON with predictions
7. JavaScript renders dashboard with real data

---

## Performance Optimization

### 1. Enable Caching
```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/v1/matches/upcoming')
@cache.cached(timeout=300)  # Cache for 5 minutes
def get_upcoming_matches():
    ...
```

### 2. Database Indexing
```python
# In models.py, add indexes:
class Match(Base):
    __tablename__ = 'match'
    
    id = Column(Integer, primary_key=True, index=True)
    match_date = Column(DateTime, index=True)
    status = Column(String, index=True)
```

### 3. Connection Pooling
```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

---

## Next Steps

1. ✅ Real data loaded
2. ✅ API endpoints working
3. ✅ Frontend connected
4. Now: Deploy to production (see DEPLOYMENT_GUIDE.md)
5. Then: Add monitoring & alerting
6. Finally: Scale to multiple servers

---

## Support

**Questions?**
- Check browser console for errors (F12)
- Check server logs for API errors
- Check database is populated: `sqlite3 data/betOnMe.db ".tables"`
- Verify API key: Check .env file matches actual key

**Ready to deploy?**
See: `DEPLOYMENT_GUIDE.md` for cloud deployment options
