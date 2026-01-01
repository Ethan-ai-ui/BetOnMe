"""
BetOnMe Betting Simulator - Flask Web App
Place bets with dummy money on real football matches
"""
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import os
from datetime import datetime, timedelta
from pathlib import Path
from src.simulator.simulator import BettingSimulator

# Get the correct template folder
template_dir = os.path.join(os.path.dirname(__file__), 'src', 'api', 'templates')

app = Flask(__name__, template_folder=template_dir)
app.secret_key = os.environ.get('SECRET_KEY', 'betonme-simulator-secret-key')
CORS(app)

# Initialize simulator
simulator = BettingSimulator()

# Create demo users
demo_users = {
    'user1': simulator.create_user('Alice'),
    'user2': simulator.create_user('Bob'),
    'user3': simulator.create_user('Charlie')
}


@app.route('/')
def index():
    """Landing page"""
    return render_template('simulator.html')


@app.route('/api/user/create', methods=['POST'])
def create_user():
    """Create a new user"""
    data = request.json
    username = data.get('username', '').strip()
    initial_balance = float(data.get('initial_balance', 10000))
    
    if not username:
        return jsonify({'success': False, 'message': 'Username required'}), 400
    
    if len(username) < 3:
        return jsonify({'success': False, 'message': 'Username must be at least 3 characters'}), 400
    
    if initial_balance <= 0:
        return jsonify({'success': False, 'message': 'Initial balance must be positive'}), 400
    
    user_id = simulator.create_user(username, initial_balance)
    
    return jsonify({
        'success': True,
        'user_id': user_id,
        'username': username,
        'balance': initial_balance,
        'message': f'Welcome {username}! You have ${initial_balance:.2f} to bet with.'
    })


@app.route('/api/user/<user_id>/stats', methods=['GET'])
def get_user_stats(user_id):
    """Get user statistics"""
    stats = simulator.get_user_stats(user_id)
    
    if not stats:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    return jsonify({'success': True, 'stats': stats})


@app.route('/api/user/<user_id>/bets', methods=['GET'])
def get_user_bets(user_id):
    """Get user's bets"""
    user = simulator.get_user(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    bets = simulator.get_user_bets(user_id)
    
    return jsonify({
        'success': True,
        'username': user.username,
        'bets': bets
    })


@app.route('/api/user/<user_id>/recharge', methods=['POST'])
def recharge_account(user_id):
    """Recharge user account"""
    data = request.json
    amount = float(data.get('amount', 0))
    
    result = simulator.recharge_user(user_id, amount)
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400


@app.route('/api/matches', methods=['GET'])
def get_matches():
    """Get all upcoming matches with odds"""
    matches = simulator.get_upcoming_matches()
    
    for match in matches:
        # Add display info
        match['display'] = f"{match['home_team']} vs {match['away_team']}"
    
    return jsonify({
        'success': True,
        'matches': matches,
        'count': len(matches)
    })


@app.route('/api/match/<match_id>', methods=['GET'])
def get_match(match_id):
    """Get specific match details with countdown"""
    match = simulator.odds_fetcher.get_match_details(match_id)
    
    if not match:
        return jsonify({'success': False, 'message': 'Match not found'}), 404
    
    # Calculate time remaining
    try:
        kickoff = datetime.fromisoformat(match['kickoff'])
        now = datetime.now()
        time_remaining = (kickoff - now).total_seconds()
        status = 'not_started'
        
        if time_remaining < 0:
            status = 'finished'
        elif time_remaining < 2700:  # 45 minutes
            status = 'in_progress'
    except:
        time_remaining = None
        status = 'unknown'
    
    return jsonify({
        'success': True,
        'match': match,
        'time_remaining': time_remaining,
        'status': status
    })


@app.route('/api/bet/place', methods=['POST'])
def place_bet():
    """Place a bet"""
    data = request.json
    user_id = data.get('user_id')
    match_id = data.get('match_id')
    amount = float(data.get('amount', 0))
    bet_type = data.get('bet_type')  # 'home', 'draw', or 'away'
    
    result = simulator.place_bet(user_id, match_id, amount, bet_type)
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 400


@app.route('/api/match/<match_id>/simulate', methods=['POST'])
def simulate_match(match_id):
    """Check real match result and settle bets"""
    result = simulator.check_and_settle_match(match_id)
    
    if result.get('error'):
        return jsonify(result), 400
    
    return jsonify({
        'success': True,
        'data': result
    })


@app.route('/api/leaderboard', methods=['GET'])
def leaderboard():
    """Get leaderboard"""
    stats = simulator.get_leaderboard()
    
    return jsonify({
        'success': True,
        'leaderboard': stats,
        'total_users': len(stats)
    })


@app.route('/api/matches/check-results', methods=['POST'])
def check_all_results():
    """Check and settle results for all finished matches"""
    matches = simulator.get_upcoming_matches()
    settled_results = []
    
    for match in matches:
        result = simulator.check_and_settle_match(match['id'])
        if not result.get('error'):
            settled_results.append(result)
    
    return jsonify({
        'success': True,
        'checked_matches': len(matches),
        'settled_matches': len(settled_results),
        'results': settled_results
    })


@app.route('/api/demo-users', methods=['GET'])
def get_demo_users():
    """Get demo users for testing"""
    users = []
    for name, user_id in demo_users.items():
        user = simulator.get_user(user_id)
        users.append({
            'user_id': user_id,
            'username': user.username,
            'balance': user.balance,
            'name': name
        })
    
    return jsonify({
        'success': True,
        'demo_users': users
    })


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  🎰 BetOnMe Betting Simulator")
    print("="*60)
    print("\n✅ Dummy Money: Each user gets $10,000 to bet with")
    print("✅ Real Odds: Betting on Premier League matches")
    print("✅ Live Results: Simulate match outcomes")
    print("✅ Recharge: Get more money when you run out!")
    print("\n📊 Starting with demo users: Alice, Bob, Charlie")
    print("\n🌐 Open http://localhost:5000 in your browser")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=True, port=5000, host='localhost')
