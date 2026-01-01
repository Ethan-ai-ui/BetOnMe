// Dummy data generator
const dummyData = {
    upcoming: [
        {
            id: "match_001",
            home_team: "Arsenal",
            away_team: "Chelsea",
            match_date: "2025-01-04T15:00:00Z",
            predictions: {
                home_win_prob: 0.55,
                draw_prob: 0.28,
                away_win_prob: 0.17,
                confidence: 0.73
            },
            odds: {
                home_win_odds: 1.85,
                draw_odds: 3.50,
                away_win_odds: 4.20
            }
        },
        {
            id: "match_002",
            home_team: "Manchester City",
            away_team: "Liverpool",
            match_date: "2025-01-04T17:30:00Z",
            predictions: {
                home_win_prob: 0.52,
                draw_prob: 0.25,
                away_win_prob: 0.23,
                confidence: 0.68
            },
            odds: {
                home_win_odds: 1.95,
                draw_odds: 3.40,
                away_win_odds: 3.60
            }
        },
        {
            id: "match_003",
            home_team: "Manchester United",
            away_team: "Tottenham",
            match_date: "2025-01-05T14:00:00Z",
            predictions: {
                home_win_prob: 0.48,
                draw_prob: 0.30,
                away_win_prob: 0.22,
                confidence: 0.64
            },
            odds: {
                home_win_odds: 2.10,
                draw_odds: 3.30,
                away_win_odds: 3.40
            }
        },
        {
            id: "match_004",
            home_team: "Newcastle United",
            away_team: "Brighton",
            match_date: "2025-01-05T16:00:00Z",
            predictions: {
                home_win_prob: 0.58,
                draw_prob: 0.26,
                away_win_prob: 0.16,
                confidence: 0.75
            },
            odds: {
                home_win_odds: 1.75,
                draw_odds: 3.80,
                away_win_odds: 4.50
            }
        }
    ],
    value_bets: [
        {
            match_id: "match_001",
            home_team: "Arsenal",
            away_team: "Chelsea",
            outcome: "home_win",
            model_probability: 0.55,
            bookmaker_probability: 0.54,
            odds: 1.85,
            expected_value: 0.0185,
            recommended_stake: 50,
            rank: 1
        },
        {
            match_id: "match_004",
            home_team: "Newcastle United",
            away_team: "Brighton",
            outcome: "home_win",
            model_probability: 0.58,
            bookmaker_probability: 0.57,
            odds: 1.75,
            expected_value: 0.0145,
            recommended_stake: 45,
            rank: 2
        }
    ],
    history: [
        {
            match: "Liverpool 2-1 Leicester",
            date: "2025-01-02",
            outcome: "away_win",
            prediction: "away_win",
            correct: true,
            stake: 50,
            odds: 3.60,
            profit_loss: 130
        },
        {
            match: "Manchester City 3-0 Wolves",
            date: "2025-01-01",
            outcome: "home_win",
            prediction: "home_win",
            correct: true,
            stake: 60,
            odds: 1.50,
            profit_loss: 30
        },
        {
            match: "Arsenal 1-1 Fulham",
            date: "2024-12-31",
            outcome: "draw",
            prediction: "home_win",
            correct: false,
            stake: 40,
            odds: 1.85,
            profit_loss: -40
        }
    ],
    stats: {
        total_bets: 47,
        bets_won: 29,
        bets_lost: 18,
        win_rate: 0.617,
        total_profit_loss: 345.50,
        roi_percent: 8.5,
        total_staked: 4050,
        sharpe_ratio: 1.45,
        max_drawdown: -0.12,
        current_bankroll: 1345.50
    }
};

// Switch tabs
function switchTab(tabName) {
    // Hide all tabs
    const tabs = document.querySelectorAll('.tab-content');
    tabs.forEach(tab => tab.classList.remove('active'));
    
    // Remove active class from buttons
    const buttons = document.querySelectorAll('.tab-button');
    buttons.forEach(btn => btn.classList.remove('active'));
    
    // Show selected tab
    document.getElementById(tabName).classList.add('active');
    
    // Add active class to clicked button
    event.target.classList.add('active');
    
    // Load content
    loadTabContent(tabName);
}

// Load tab content
function loadTabContent(tabName) {
    switch(tabName) {
        case 'upcoming':
            loadUpcomingMatches();
            break;
        case 'value-bets':
            loadValueBets();
            break;
        case 'history':
            loadHistory();
            break;
        case 'stats':
            loadStats();
            break;
    }
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    const options = { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    return date.toLocaleDateString('en-US', options);
}

// Convert probability to percentage
function toPercent(prob) {
    return (prob * 100).toFixed(1);
}

// Load upcoming matches
function loadUpcomingMatches() {
    const content = document.getElementById('upcomingContent');
    
    if (dummyData.upcoming.length === 0) {
        content.innerHTML = '<div class="no-data"><div class="no-data-icon">📭</div>No upcoming matches</div>';
        return;
    }
    
    let html = '';
    dummyData.upcoming.forEach(match => {
        const pred = match.predictions;
        const odds = match.odds;
        
        // Calculate implied probabilities
        const homeImplied = (1 / odds.home_win_odds);
        const drawImplied = (1 / odds.draw_odds);
        const awayImplied = (1 / odds.away_win_odds);
        
        // Check for value bets
        const hasValue = (pred.home_win_prob > homeImplied) || (pred.away_win_prob > awayImplied) || (pred.draw_prob > drawImplied);
        
        html += `
            <div class="match-card">
                <div class="match-header">
                    <div class="match-teams">
                        <div class="match-date">${formatDate(match.match_date)}</div>
                        <div class="teams-row">
                            <div class="team">${match.home_team}</div>
                            <div class="vs">vs</div>
                            <div class="team">${match.away_team}</div>
                        </div>
                    </div>
                    <div class="match-status">
                        <span class="status-badge status-upcoming">Upcoming</span>
                        ${hasValue ? '<span class="value-bet-badge">✓ VALUE</span>' : ''}
                    </div>
                </div>
                
                <div class="predictions">
                    <div class="prediction home">
                        <div class="outcome-label">Home Win</div>
                        <div class="probability">${toPercent(pred.home_win_prob)}%</div>
                        <div class="confidence">Confidence: ${toPercent(pred.confidence)}</div>
                    </div>
                    <div class="prediction draw">
                        <div class="outcome-label">Draw</div>
                        <div class="probability">${toPercent(pred.draw_prob)}%</div>
                        <div class="confidence">vs Bookmaker</div>
                    </div>
                    <div class="prediction away">
                        <div class="outcome-label">Away Win</div>
                        <div class="probability">${toPercent(pred.away_win_prob)}%</div>
                        <div class="confidence">Confidence: ${toPercent(pred.confidence)}</div>
                    </div>
                </div>
                
                <div class="odds-row">
                    <div class="odds-item">
                        <div class="odds-label">Home Win Odds</div>
                        <div class="odds-value">${odds.home_win_odds.toFixed(2)}</div>
                    </div>
                    <div class="odds-item">
                        <div class="odds-label">Draw Odds</div>
                        <div class="odds-value">${odds.draw_odds.toFixed(2)}</div>
                    </div>
                    <div class="odds-item">
                        <div class="odds-label">Away Win Odds</div>
                        <div class="odds-value">${odds.away_win_odds.toFixed(2)}</div>
                    </div>
                </div>
            </div>
        `;
    });
    
    content.innerHTML = html;
}

// Load value bets
function loadValueBets() {
    const content = document.getElementById('valueBetsContent');
    
    if (dummyData.value_bets.length === 0) {
        content.innerHTML = '<div class="no-data"><div class="no-data-icon">💎</div>No value bets at the moment</div>';
        return;
    }
    
    let html = '';
    dummyData.value_bets.forEach((bet, index) => {
        const evPercent = (bet.expected_value * 100).toFixed(2);
        
        html += `
            <div class="bet-card">
                <div class="bet-header">
                    <div>
                        <div class="bet-match">#${bet.rank}: ${bet.home_team} vs ${bet.away_team}</div>
                        <div style="color: #999; font-size: 0.9em; margin-top: 5px;">Match ID: ${bet.match_id}</div>
                    </div>
                    <div class="bet-outcome">${bet.outcome.replace('_', ' ').toUpperCase()}</div>
                </div>
                
                <div class="bet-details">
                    <div class="bet-detail">
                        <div class="bet-detail-label">Odds</div>
                        <div class="bet-detail-value">${bet.odds.toFixed(2)}</div>
                    </div>
                    <div class="bet-detail">
                        <div class="bet-detail-label">Model Prob</div>
                        <div class="bet-detail-value">${toPercent(bet.model_probability)}%</div>
                    </div>
                    <div class="bet-detail">
                        <div class="bet-detail-label">Bookmaker Prob</div>
                        <div class="bet-detail-value">${toPercent(bet.bookmaker_probability)}%</div>
                    </div>
                    <div class="bet-detail">
                        <div class="bet-detail-label">Expected Value</div>
                        <div class="bet-detail-value ev-positive">+${evPercent}%</div>
                    </div>
                </div>
                
                <div class="metric">
                    <div class="metric-label">Recommended Stake: <strong>$${bet.recommended_stake}</strong></div>
                    <div class="metric-label" style="margin-top: 5px;">Expected Profit: <strong style="color: #4caf50;">$${(bet.recommended_stake * bet.expected_value).toFixed(2)}</strong></div>
                </div>
            </div>
        `;
    });
    
    content.innerHTML = html;
}

// Load history
function loadHistory() {
    const content = document.getElementById('historyContent');
    
    if (dummyData.history.length === 0) {
        content.innerHTML = '<div class="no-data"><div class="no-data-icon">📭</div>No betting history</div>';
        return;
    }
    
    let html = '';
    dummyData.history.forEach(bet => {
        const profitClass = bet.profit_loss > 0 ? 'positive' : 'negative';
        const profitSign = bet.profit_loss > 0 ? '+' : '';
        const statusIcon = bet.correct ? '✓' : '✗';
        const statusColor = bet.correct ? '#4caf50' : '#f44336';
        
        html += `
            <div class="bet-card" style="border-left-color: ${statusColor};">
                <div class="bet-header">
                    <div>
                        <div class="bet-match">${bet.match}</div>
                        <div style="color: #999; font-size: 0.9em; margin-top: 5px;">${bet.date}</div>
                    </div>
                    <div style="display: flex; gap: 10px;">
                        <div class="bet-outcome">${bet.prediction.replace('_', ' ').toUpperCase()}</div>
                        <div class="bet-outcome" style="background: ${statusColor};">${statusIcon} ${bet.correct ? 'WIN' : 'LOSS'}</div>
                    </div>
                </div>
                
                <div class="bet-details">
                    <div class="bet-detail">
                        <div class="bet-detail-label">Stake</div>
                        <div class="bet-detail-value">$${bet.stake}</div>
                    </div>
                    <div class="bet-detail">
                        <div class="bet-detail-label">Odds</div>
                        <div class="bet-detail-value">${bet.odds.toFixed(2)}</div>
                    </div>
                    <div class="bet-detail">
                        <div class="bet-detail-label">Result</div>
                        <div class="bet-detail-value">${bet.outcome.replace('_', ' ')}</div>
                    </div>
                    <div class="bet-detail">
                        <div class="bet-detail-label">P/L</div>
                        <div class="bet-detail-value ${profitClass}">${profitSign}$${bet.profit_loss.toFixed(2)}</div>
                    </div>
                </div>
            </div>
        `;
    });
    
    content.innerHTML = html;
}

// Load stats
function loadStats() {
    const content = document.getElementById('statsContent');
    const stats = dummyData.stats;
    const roiPercent = stats.roi_percent.toFixed(2);
    
    const html = `
        <div class="stats-grid">
            <div class="stat-card">
                <h3>📊 Betting Performance</h3>
                <div class="stat-item">
                    <span class="stat-item-label">Total Bets</span>
                    <span class="stat-item-value">${stats.total_bets}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">Bets Won</span>
                    <span class="stat-item-value positive">${stats.bets_won}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">Bets Lost</span>
                    <span class="stat-item-value negative">${stats.bets_lost}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">Win Rate</span>
                    <span class="stat-item-value positive">${(stats.win_rate * 100).toFixed(1)}%</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">Total Staked</span>
                    <span class="stat-item-value">$${stats.total_staked}</span>
                </div>
            </div>
            
            <div class="stat-card">
                <h3>💰 Financial Metrics</h3>
                <div class="stat-item">
                    <span class="stat-item-label">Total Profit/Loss</span>
                    <span class="stat-item-value positive">+$${stats.total_profit_loss.toFixed(2)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">ROI</span>
                    <span class="stat-item-value positive">+${roiPercent}%</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">Current Bankroll</span>
                    <span class="stat-item-value">$${stats.current_bankroll.toFixed(2)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">Sharpe Ratio</span>
                    <span class="stat-item-value">${stats.sharpe_ratio.toFixed(2)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-item-label">Max Drawdown</span>
                    <span class="stat-item-value negative">${(stats.max_drawdown * 100).toFixed(1)}%</span>
                </div>
            </div>
        </div>
    `;
    
    content.innerHTML = html;
    
    // Update header stats
    document.getElementById('roi').textContent = `+${roiPercent}%`;
    document.getElementById('winRate').textContent = `${(stats.win_rate * 100).toFixed(0)}%`;
    document.getElementById('bankroll').textContent = `$${stats.current_bankroll.toFixed(0)}`;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadUpcomingMatches();
});
