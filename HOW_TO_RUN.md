# 🎯 How to See the Frontend - Step by Step

## Option 1: Easy Way (Recommended) 🚀

### Windows Users
```bash
# Just double-click this file or run in terminal:
run.bat
```

The script will:
1. Create virtual environment (if needed)
2. Install all dependencies
3. Initialize the database
4. Start the server
5. Open your browser automatically

### Mac/Linux Users
```bash
chmod +x run.sh
./run.sh
```

Then open browser to: `http://localhost:5000`

---

## Option 2: Manual Setup

### Step 1: Open Terminal/PowerShell
Navigate to the `BetOnMe` folder:
```bash
cd c:\Users\Prithak Koirala\Documents\BetOnMe
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal line.

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- SQLAlchemy (database)
- scikit-learn, XGBoost (ML models)
- pandas, numpy (data processing)
- And more...

### Step 5: Initialize Database
```bash
python -c "from src.database.models import init_db; init_db()"
```

You should see: `betonme.db` file created in the project folder

### Step 6: Start the Server
```bash
python main.py
```

You should see:
```
 * Serving Flask app 'src.api.app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### Step 7: Open in Browser
Open your web browser and go to:
```
http://localhost:5000
```

---

## What You'll See 🎨

When you open `http://localhost:5000`, you'll see a beautiful dashboard with:

### Top Section - Header Stats
```
⚽ BetOnMe
ML-Powered Premier League Betting Predictions

ROI: +8.5%  |  Win Rate: 62%  |  Bankroll: $1,085
```

### Four Main Tabs

#### 1. 📅 Upcoming Matches
Shows 4 dummy matches with:
- Team names and match dates
- **Model predictions**: Home Win 55%, Draw 28%, Away Win 17%
- **Confidence score**: 73%
- **Current odds**: 1.85, 3.50, 4.20
- **Value indicator**: Green badge if value bet exists

Example:
```
Arsenal vs Chelsea - Jan 4, 2025 3:00 PM
Home Win: 55% | Draw: 28% | Away Win: 17%
Odds: 1.85 | 3.50 | 4.20
✓ VALUE BET FOUND
```

#### 2. 💎 Value Bets
Shows 2 identified opportunities where the model thinks the probability is better than bookmaker odds:

```
#1: Arsenal vs Chelsea
Outcome: HOME WIN
Odds: 1.85
Model Probability: 55%
Bookmaker Probability: 54%
Expected Value: +1.85%
Recommended Stake: $50
Expected Profit: $9.25
```

#### 3. 📊 Betting History
Shows 3 past bets with results:

```
Liverpool 2-1 Leicester | Jan 2, 2025 | WIN ✓
Predicted: Away Win | Odds: 3.60 | Stake: $50 | Profit: +$130

Man City 3-0 Wolves | Jan 1, 2025 | WIN ✓
Predicted: Home Win | Odds: 1.50 | Stake: $60 | Profit: +$30

Arsenal 1-1 Fulham | Dec 31, 2024 | LOSS ✗
Predicted: Home Win | Odds: 1.85 | Stake: $40 | Loss: -$40
```

#### 4. 📈 Performance Statistics
Shows comprehensive metrics:

```
BETTING PERFORMANCE          |  FINANCIAL METRICS
────────────────────────────────────────────────
Total Bets: 47              |  Total P/L: +$345.50
Bets Won: 29                |  ROI: +8.5%
Bets Lost: 18               |  Current Bankroll: $1,345.50
Win Rate: 61.7%             |  Sharpe Ratio: 1.45
Total Staked: $4,050        |  Max Drawdown: -12%
```

---

## Features of the Dashboard 🌟

✅ **Interactive Tabs** - Switch between different views
✅ **Responsive Design** - Works on desktop, tablet, mobile
✅ **Beautiful UI** - Purple gradient theme with smooth animations
✅ **Dummy Data** - Pre-loaded with sample matches and bets
✅ **Real Calculations** - Shows how EV, ROI, Sharpe ratio are calculated
✅ **Card-based Layout** - Easy to read and navigate
✅ **Color Coding** - Green for wins/value, Red for losses/risk
✅ **Status Badges** - Shows upcoming/live/completed status

---

## 📁 Files Included

```
Frontend Files:
├── src/api/templates/index.html   (Main dashboard UI - 500 lines)
├── src/api/static/app.js          (Dummy data + logic - 400 lines)
├── src/api/app.py                 (Flask backend - updated to serve UI)
├── run.bat                         (One-click startup for Windows)
├── run.sh                          (One-click startup for Mac/Linux)
└── FRONTEND_GUIDE.md               (Detailed guide)
```

---

## 🔄 How the Frontend Works

```
User Opens http://localhost:5000
                    ↓
        Flask serves index.html
                    ↓
    JavaScript loads dummy data from app.js
                    ↓
    User sees beautiful dashboard with sample data
                    ↓
    User clicks tabs to see different views
```

---

## 🚀 Next: Connect to Real Data

Once you're happy with the UI, you can connect it to real data by:

1. **Get API Key**: Sign up at https://www.football-data.org/
2. **Update .env**: Add your API key
3. **Modify JavaScript**: Change from dummy data to real API calls

Example modification:
```javascript
// OLD (dummy data)
const dummyData = { ... };

// NEW (real data)
async function fetchRealData() {
    const response = await fetch('/api/v1/matches/upcoming');
    return await response.json();
}
```

---

## ❓ Troubleshooting

### "Port 5000 already in use"
```bash
# Use different port
python -c "from src.api.app import app; app.run(port=5001)"
# Then visit: http://localhost:5001
```

### "Module not found" error
Make sure you're in the project root and installed dependencies:
```bash
cd BetOnMe
pip install -r requirements.txt
```

### "Templates not found"
Check file structure matches:
```
BetOnMe/
├── src/api/
│   ├── app.py
│   ├── templates/
│   │   └── index.html  ← This file must exist
│   └── static/
│       └── app.js      ← This file must exist
```

### Dashboard shows but no styling
Hard refresh browser:
- Windows: `Ctrl + Shift + R`
- Mac: `Cmd + Shift + R`

---

## 📊 Example Dashboard Output

```
┌─────────────────────────────────────────────────────────────┐
│  ⚽ BetOnMe - ML-Powered Premier League Predictions       │
│  ROI: +8.5%  │  Win Rate: 62%  │  Bankroll: $1,085        │
└─────────────────────────────────────────────────────────────┘

[📅 Upcoming] [💎 Value Bets] [📊 History] [📈 Stats]

┌─────────────────────────────────────────────────────────────┐
│ Arsenal vs Chelsea | Jan 4, 3:00 PM                        │
│                                                             │
│ Home Win: 55%        Draw: 28%        Away Win: 17%        │
│ Confidence: 73%      Confidence: 73%  Confidence: 73%      │
│                                                             │
│ Odds: 1.85  │  Odds: 3.50  │  Odds: 4.20                  │
│ ✓ VALUE BET                                                │
└─────────────────────────────────────────────────────────────┘

[More matches below...]
```

---

## 🎓 Learning Path

1. **See the UI** (You are here!)
2. **Understand the code** - Read DEVELOPMENT.md
3. **Get real data** - Set up API key
4. **Train models** - See SETUP.md
5. **Run backtests** - Validate your strategy
6. **Deploy live** - Connect to real bookmakers

---

## 💡 Pro Tips

✅ Keep this running in the background while developing
✅ Use browser DevTools (F12) to inspect HTML/CSS
✅ Check console for JavaScript errors
✅ Modify dummy data in `app.js` to test different scenarios
✅ The API endpoints are ready to connect real data to

---

## 🎉 You're All Set!

Your beautiful, functional betting prediction dashboard is ready to go.

**Next up**: Get real data and train your models!

Questions? Check:
- FRONTEND_GUIDE.md (detailed frontend guide)
- SETUP.md (installation)
- DEVELOPMENT.md (architecture)
- QUICK_REFERENCE.md (commands)

---

**Happy predicting! 🚀📈**
