# 🚀 Running the BetOnMe Frontend

## Quick Start (2 minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Initialize Database
```bash
python -c "from src.database.models import init_db; init_db()"
```

### Step 3: Run the Server
```bash
python main.py
```

You should see:
```
 * Serving Flask app
 * Running on http://0.0.0.0:5000
```

### Step 4: Open in Browser
Open your browser and go to:
```
http://localhost:5000
```

## What You'll See

### 🎨 Dashboard Features

**1. Header with Summary Stats**
- Current ROI (+8.5%)
- Win Rate (62%)
- Current Bankroll ($1,345)

**2. Four Main Tabs**

#### 📅 Upcoming Matches
- Next matches with predictions
- Model probability vs bookmaker odds
- Confidence scores
- Value bet indicators

#### 💎 Value Bets (Top Opportunities)
- Ranked by expected value
- Shows where model prob > bookmaker prob
- Recommended stake sizes
- Expected profit calculations

#### 📊 Betting History
- Past bets with results
- Win/Loss status
- Profit/Loss for each bet
- Tracking predictions vs outcomes

#### 📈 Performance Statistics
- Total bets placed: 47
- Win rate: 61.7%
- ROI: +8.5%
- Sharpe ratio: 1.45
- Max drawdown: -12%

## Dummy Data Included

The frontend comes with sample data to show you how it looks:

**4 Upcoming Matches:**
- Arsenal vs Chelsea
- Manchester City vs Liverpool
- Manchester United vs Tottenham
- Newcastle United vs Brighton

**2 Value Bet Opportunities:**
- Arsenal Home Win (1.85 odds, +1.85% EV)
- Newcastle Home Win (1.75 odds, +1.45% EV)

**3 Historical Bets:**
- Liverpool 2-1 Leicester (WIN, +$130)
- Man City 3-0 Wolves (WIN, +$30)
- Arsenal 1-1 Fulham (LOSS, -$40)

## File Structure

```
src/api/
├── app.py                    # Flask application
├── templates/
│   └── index.html           # Main dashboard UI
└── static/
    └── app.js               # JavaScript with dummy data
```

## Customizing the Dummy Data

To modify dummy data, edit `src/api/static/app.js`:

```javascript
const dummyData = {
    upcoming: [ ... ],      // Add/modify matches
    value_bets: [ ... ],    // Add/modify bets
    history: [ ... ],       // Add/modify history
    stats: { ... }          // Update stats
};
```

## Connecting to Real Data

Once you have the API and database working, modify the JavaScript to fetch from the Flask API instead:

```javascript
// Replace dummy data loading with real API calls
async function loadUpcomingMatches() {
    const response = await fetch('/api/v1/matches/upcoming');
    const data = await response.json();
    // Render data...
}
```

## Browser Support

Works on:
- ✅ Chrome/Edge (latest)
- ✅ Firefox (latest)
- ✅ Safari (latest)
- ✅ Mobile browsers

## Mobile View

The dashboard is fully responsive:
- Single column layout on mobile
- Touch-friendly buttons
- Readable text sizes
- Smooth scrolling

## Performance

- ⚡ Loads instantly (all dummy data in JS)
- 📱 Responsive and smooth animations
- 🎨 Modern gradient UI
- 📊 Interactive data display

## Troubleshooting

**Port 5000 already in use?**
```bash
# Run on different port
python -c "from src.api.app import app; app.run(port=5001)"
```

**Templates not found?**
- Make sure you're running from the project root: `cd BetOnMe/`
- Check folder structure: `src/api/templates/index.html` exists

**Styles not loading?**
- Check browser console (F12) for errors
- Hard refresh page (Ctrl+Shift+R on Windows)

## Next Steps

1. **Real Data Integration**
   - Get football-data.co.uk API key
   - Modify Flask endpoints to fetch real data
   - Update JavaScript to call the endpoints

2. **Database Integration**
   - Store predictions and outcomes in database
   - Track betting performance over time
   - Build historical reports

3. **Advanced Features**
   - Live match updates
   - WebSocket for real-time odds
   - User authentication
   - Export reports

## Example Flask Endpoint Call (from JS)

```javascript
async function loadRealData() {
    try {
        const response = await fetch('/api/v1/matches/upcoming?days_ahead=7');
        const data = await response.json();
        
        if (data.success) {
            // Use real data instead of dummy data
            dummyData.upcoming = data.matches;
            loadUpcomingMatches();
        }
    } catch (error) {
        console.error('Error loading data:', error);
    }
}
```

---

**Enjoy your BetOnMe dashboard! 🎉**
