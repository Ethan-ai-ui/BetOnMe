// BetOnMe Dashboard Application
// Supports both dummy data (development) and real API (production)

// Configuration
const API_BASE = '/api/v1';
const USE_DUMMY_DATA = true; // Set to false when API is ready

// Dummy data generator (for development)
const dummyData = {
    upcoming: [
        {
            id: "match_001",
            homeTeam: "Arsenal",
            awayTeam: "Chelsea",
            date: "2025-01-04T15:00:00Z",
            prediction: { homeWin: 0.55, draw: 0.28, awayWin: 0.17, confidence: 0.73 },
            odds: { homeWin: 1.85, draw: 3.50, awayWin: 4.20 }
        },
        {
            id: "match_002",
            homeTeam: "Manchester City",
            awayTeam: "Liverpool",
            date: "2025-01-04T17:30:00Z",
            prediction: { homeWin: 0.52, draw: 0.25, awayWin: 0.23, confidence: 0.68 },
            odds: { homeWin: 1.95, draw: 3.40, awayWin: 3.60 }
        },
        {
            id: "match_003",
            homeTeam: "Manchester United",
            awayTeam: "Tottenham",
            date: "2025-01-05T14:00:00Z",
            prediction: { homeWin: 0.48, draw: 0.30, awayWin: 0.22, confidence: 0.64 },
            odds: { homeWin: 2.10, draw: 3.25, awayWin: 3.40 }
        },
        {
            id: "match_004",
            homeTeam: "Newcastle",
            awayTeam: "Brighton",
            date: "2025-01-05T16:30:00Z",
            prediction: { homeWin: 0.60, draw: 0.22, awayWin: 0.18, confidence: 0.70 },
            odds: { homeWin: 1.75, draw: 3.75, awayWin: 4.50 }
        }
    ],
    valueBets: [
        {
            id: "vb_001",
            matchId: "match_001",
            homeTeam: "Arsenal",
            awayTeam: "Chelsea",
            prediction: 0.55,
            bookmakerOdds: 1.85,
            impliedProbability: 0.54,
            expectedValue: 0.012,
            recommendedBet: "Home Win",
            recommendedStake: 50,
            confidence: 0.73,
            status: "value"
        },
        {
            id: "vb_002",
            matchId: "match_003",
            homeTeam: "Manchester United",
            awayTeam: "Tottenham",
            prediction: 0.48,
            bookmakerOdds: 2.10,
            impliedProbability: 0.476,
            expectedValue: 0.008,
            recommendedBet: "Home Win",
            recommendedStake: 40,
            confidence: 0.64,
            status: "value"
        }
    ],
    history: [
        {
            id: "bet_001",
            matchId: "match_001",
            homeTeam: "Liverpool",
            awayTeam: "Man City",
            betType: "Home Win",
            odds: 2.50,
            stake: 100,
            status: "WON",
            result: "WIN",
            returnAmount: 250,
            pnl: 150,
            placedAt: "2025-01-02T10:30:00Z"
        },
        {
            id: "bet_002",
            matchId: "match_002",
            homeTeam: "Chelsea",
            awayTeam: "Arsenal",
            betType: "Draw",
            odds: 3.40,
            stake: 80,
            status: "LOST",
            result: "LOST",
            returnAmount: 0,
            pnl: -80,
            placedAt: "2024-12-28T14:15:00Z"
        },
        {
            id: "bet_003",
            matchId: "match_003",
            homeTeam: "Tottenham",
            awayTeam: "Brighton",
            betType: "Away Win",
            odds: 4.10,
            stake: 60,
            status: "WON",
            result: "WIN",
            returnAmount: 246,
            pnl: 186,
            placedAt: "2024-12-25T11:00:00Z"
        }
    ],
    stats: {
        totalBets: 47,
        wonBets: 29,
        lostBets: 18,
        winRate: 0.617,
        roi: 0.085,
        bankroll: 1085.50,
        averageOdds: 2.34,
        sharpeRatio: 1.45,
        maxDrawdown: 0.12,
        totalStaked: 2340,
        totalReturns: 2519.50
    }
};

// ============================================================================
// API FUNCTIONS
// ============================================================================

async function fetchFromAPI(endpoint) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`);
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error(`API Error (${endpoint}):`, error);
        return null;
    }
}

async function getUpcomingMatches() {
    if (USE_DUMMY_DATA) {
        return dummyData.upcoming;
    }
    
    try {
        const response = await fetchFromAPI('/matches/upcoming');
        return response && response.data ? response.data : dummyData.upcoming;
    } catch {
        return dummyData.upcoming;
    }
}

async function getValueBets() {
    if (USE_DUMMY_DATA) {
        return dummyData.valueBets;
    }
    
    try {
        const response = await fetchFromAPI('/bets/value');
        return response && response.data ? response.data : dummyData.valueBets;
    } catch {
        return dummyData.valueBets;
    }
}

async function getBettingHistory() {
    if (USE_DUMMY_DATA) {
        return dummyData.history;
    }
    
    try {
        const response = await fetchFromAPI('/history/bets');
        return response && response.data ? response.data : dummyData.history;
    } catch {
        return dummyData.history;
    }
}

async function getStats() {
    if (USE_DUMMY_DATA) {
        return dummyData.stats;
    }
    
    try {
        const response = await fetchFromAPI('/stats/summary');
        return response && response.stats ? response.stats : dummyData.stats;
    } catch {
        return dummyData.stats;
    }
}

// ============================================================================
// UI FUNCTIONS
// ============================================================================

function switchTab(tabName) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.style.display = 'none';
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    const selectedTab = document.getElementById(`${tabName}-content`);
    if (selectedTab) {
        selectedTab.style.display = 'block';
    }
    
    // Add active class to clicked button
    event.target.classList.add('active');
    
    // Load data for the tab
    if (tabName === 'upcoming') loadUpcomingMatches();
    if (tabName === 'valuebets') loadValueBets();
    if (tabName === 'history') loadHistory();
    if (tabName === 'stats') loadStats();
}

async function loadUpcomingMatches() {
    const matches = await getUpcomingMatches();
    const container = document.getElementById('upcoming-matches');
    
    if (!container) return;
    
    container.innerHTML = matches.map(match => `
        <div class="match-card">
            <div class="match-header">
                <div class="team team-home">
                    <div class="team-name">${match.homeTeam}</div>
                </div>
                <div class="vs">VS</div>
                <div class="team team-away">
                    <div class="team-name">${match.awayTeam}</div>
                </div>
            </div>
            <div class="match-date">${formatDate(match.date)}</div>
            
            <div class="predictions">
                <div class="prediction-row">
                    <span class="label">Home Win</span>
                    <span class="pred-prob">${toPercent(match.prediction.homeWin)}</span>
                    <span class="odds">@ ${match.odds.homeWin}</span>
                </div>
                <div class="prediction-row">
                    <span class="label">Draw</span>
                    <span class="pred-prob">${toPercent(match.prediction.draw)}</span>
                    <span class="odds">@ ${match.odds.draw}</span>
                </div>
                <div class="prediction-row">
                    <span class="label">Away Win</span>
                    <span class="pred-prob">${toPercent(match.prediction.awayWin)}</span>
                    <span class="odds">@ ${match.odds.awayWin}</span>
                </div>
            </div>
            
            <div class="confidence">
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${match.prediction.confidence * 100}%"></div>
                </div>
                <span class="confidence-text">Confidence: ${toPercent(match.prediction.confidence)}</span>
            </div>
        </div>
    `).join('');
}

async function loadValueBets() {
    const bets = await getValueBets();
    const container = document.getElementById('value-bets');
    
    if (!container) return;
    
    container.innerHTML = bets.map(bet => `
        <div class="bet-card value">
            <div class="bet-header">
                <span class="status-badge value-badge">VALUE BET</span>
                <span class="ev-badge">EV: +${(bet.expectedValue * 100).toFixed(1)}%</span>
            </div>
            
            <div class="match-info">
                <strong>${bet.homeTeam} vs ${bet.awayTeam}</strong>
                <div class="bet-details">
                    <div class="detail-row">
                        <span>Recommended:</span>
                        <strong>${bet.recommendedBet}</strong>
                    </div>
                    <div class="detail-row">
                        <span>Model Probability:</span>
                        <strong>${toPercent(bet.prediction)}</strong>
                    </div>
                    <div class="detail-row">
                        <span>Bookmaker Odds:</span>
                        <strong>${bet.bookmakerOdds}</strong>
                    </div>
                    <div class="detail-row">
                        <span>Implied Probability:</span>
                        <strong>${toPercent(bet.impliedProbability)}</strong>
                    </div>
                    <div class="detail-row">
                        <span>Recommended Stake:</span>
                        <strong>$${bet.recommendedStake.toFixed(2)}</strong>
                    </div>
                </div>
            </div>
            
            <button class="btn-place-bet" onclick="placeBet(${bet.id})">Place Bet Now</button>
        </div>
    `).join('');
}

async function loadHistory() {
    const history = await getBettingHistory();
    const container = document.getElementById('betting-history');
    
    if (!container) return;
    
    container.innerHTML = history.map(bet => {
        const isWon = bet.status === 'WON' || bet.result === 'WIN';
        const statusClass = isWon ? 'won' : 'lost';
        const statusText = isWon ? 'WON' : 'LOST';
        const pnlClass = bet.pnl >= 0 ? 'positive' : 'negative';
        const pnlText = bet.pnl >= 0 ? '+' : '';
        
        return `
            <div class="history-card">
                <div class="history-header">
                    <div>
                        <strong>${bet.homeTeam} vs ${bet.awayTeam}</strong>
                        <span class="small">${formatDate(bet.placedAt)}</span>
                    </div>
                    <span class="status-badge ${statusClass}">${statusText}</span>
                </div>
                
                <div class="history-details">
                    <div class="detail">
                        <span>Bet Type:</span>
                        <strong>${bet.betType}</strong>
                    </div>
                    <div class="detail">
                        <span>Odds:</span>
                        <strong>${bet.odds}</strong>
                    </div>
                    <div class="detail">
                        <span>Stake:</span>
                        <strong>$${bet.stake.toFixed(2)}</strong>
                    </div>
                    <div class="detail">
                        <span>P/L:</span>
                        <strong class="pnl ${pnlClass}">${pnlText}$${Math.abs(bet.pnl).toFixed(2)}</strong>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

async function loadStats() {
    const stats = await getStats();
    const container = document.getElementById('stats-content');
    
    if (!container) return;
    
    const roiClass = stats.roi >= 0.05 ? 'positive' : (stats.roi >= 0 ? 'neutral' : 'negative');
    
    container.innerHTML = `
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Total Bets</div>
                <div class="stat-value">${stats.totalBets}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Won Bets</div>
                <div class="stat-value">${stats.wonBets}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Lost Bets</div>
                <div class="stat-value">${stats.lostBets}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Win Rate</div>
                <div class="stat-value">${toPercent(stats.winRate)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">ROI</div>
                <div class="stat-value ${roiClass}">${(stats.roi * 100).toFixed(1)}%</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Bankroll</div>
                <div class="stat-value">$${stats.bankroll.toFixed(2)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Avg Odds</div>
                <div class="stat-value">${stats.averageOdds.toFixed(2)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Sharpe Ratio</div>
                <div class="stat-value">${stats.sharpeRatio.toFixed(2)}</div>
            </div>
        </div>
    `;
    
    // Update header stats
    updateHeaderStats(stats);
}

function updateHeaderStats(stats) {
    const roiElement = document.querySelector('[data-stat="roi"]');
    const winRateElement = document.querySelector('[data-stat="winrate"]');
    const bankrollElement = document.querySelector('[data-stat="bankroll"]');
    
    if (roiElement) roiElement.textContent = (stats.roi * 100).toFixed(1) + '%';
    if (winRateElement) winRateElement.textContent = toPercent(stats.winRate);
    if (bankrollElement) bankrollElement.textContent = '$' + stats.bankroll.toFixed(2);
}

function placeBet(betId) {
    alert(`Placing bet ${betId}... (Feature coming soon)`);
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

function formatDate(dateString) {
    const date = new Date(dateString);
    const options = { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    return date.toLocaleDateString('en-US', options);
}

function toPercent(value) {
    return (value * 100).toFixed(1) + '%';
}

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('BetOnMe Dashboard loaded');
    console.log(`Data mode: ${USE_DUMMY_DATA ? 'DUMMY DATA (Development)' : 'REAL API (Production)'}`);
    
    // Load initial stats
    loadStats();
    
    // Load upcoming matches by default
    loadUpcomingMatches();
});
