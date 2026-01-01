#!/usr/bin/env python
"""
BetOnMe Flask Application with Authentication
"""
import os
import sys
from pathlib import Path
from functools import wraps
from datetime import datetime, timedelta
import jwt
import json

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from flask import Flask, render_template, send_from_directory, jsonify, request, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

from src.database.models import (
    init_db, SessionLocal, User, Team, Match, 
    UserPrediction, UserBet
)
from src.data_collection.odds_collector import OddsCollector, get_sample_odds
from src.features.engineer import FeatureEngineer
from src.models.predictor import ModelTrainer

load_dotenv()

app = Flask(__name__, static_folder='src/api/static', static_url_path='/static')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JWT_SECRET'] = os.getenv('JWT_SECRET', 'jwt-secret-key')

# Initialize database
init_db()

# OAuth/JWT configuration
JWT_SECRET = app.config['JWT_SECRET']
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION = timedelta(days=7)


def generate_token(user_id: int) -> str:
    """Generate JWT token"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + JWT_EXPIRATION,
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def verify_token(token: str) -> dict:
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token missing'}), 401
        
        try:
            token = token.split('Bearer ')[-1]
            payload = verify_token(token)
            if not payload:
                return jsonify({'error': 'Invalid token'}), 401
            request.user_id = payload['user_id']
        except:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    
    return decorated


# ==================== PAGES ====================

@app.route('/')
def landing():
    """Landing page with login/signup/demo buttons"""
    return send_from_directory(app.static_folder, 'landing.html')


@app.route('/auth')
def auth_page():
    """Authentication page (login/signup)"""
    return send_from_directory(app.static_folder, 'auth.html')


@app.route('/dashboard')
def dashboard():
    """Main dashboard - requires login or demo mode"""
    return send_from_directory(app.static_folder, 'dashboard.html')


# ==================== AUTHENTICATION ENDPOINTS ====================

@app.route('/api/signup', methods=['POST'])
def signup():
    """Sign up new user"""
    data = request.get_json()
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    # Validation
    if not username or len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters'}), 400
    
    if not email or '@' not in email:
        return jsonify({'error': 'Valid email is required'}), 400
    
    if not password or len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    session = SessionLocal()
    
    try:
        # Check if user exists
        existing_user = session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            if existing_user.username == username:
                return jsonify({'error': 'Username already exists'}), 400
            else:
                return jsonify({'error': 'Email already registered'}), 400
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            balance=1000.0,  # Starting bankroll
            total_profit_loss=0.0
        )
        
        session.add(user)
        session.commit()
        
        # Generate token
        token = generate_token(user.id)
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'balance': user.balance,
                'total_profit_loss': user.total_profit_loss,
                'bets_placed': user.bets_placed,
                'bets_won': user.bets_won
            }
        }), 201
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/api/login', methods=['POST'])
def login():
    """Login user"""
    data = request.get_json()
    
    username_or_email = data.get('username', '').strip()
    password = data.get('password', '')
    
    if not username_or_email or not password:
        return jsonify({'error': 'Username/email and password required'}), 400
    
    session = SessionLocal()
    
    try:
        # Find user
        user = session.query(User).filter(
            (User.username == username_or_email) | (User.email == username_or_email)
        ).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Generate token
        token = generate_token(user.id)
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'balance': user.balance,
                'total_profit_loss': user.total_profit_loss,
                'bets_placed': user.bets_placed,
                'bets_won': user.bets_won
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/api/user', methods=['GET'])
@token_required
def get_user():
    """Get current user info"""
    session = SessionLocal()
    
    try:
        user = session.query(User).filter(User.id == request.user_id).first()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'balance': user.balance,
            'total_profit_loss': user.total_profit_loss,
            'bets_placed': user.bets_placed,
            'bets_won': user.bets_won,
            'win_rate': (user.bets_won / user.bets_placed * 100) if user.bets_placed > 0 else 0
        }), 200
        
    finally:
        session.close()


# ==================== DATA ENDPOINTS ====================

@app.route('/api/matches', methods=['GET'])
def get_matches():
    """Get upcoming matches"""
    demo = request.args.get('demo', 'false').lower() == 'true'
    
    session = SessionLocal()
    
    try:
        matches = session.query(Match).filter(
            Match.match_date > datetime.utcnow()
        ).order_by(Match.match_date).all()
        
        # Get odds for each match
        odds_collector = OddsCollector()
        odds_list = get_sample_odds()  # Use sample odds for demo
        
        matches_data = []
        for match in matches[:5]:  # Limit to next 5 matches
            match_info = {
                'id': match.id,
                'home_team': match.home_team.name if match.home_team else 'Unknown',
                'away_team': match.away_team.name if match.away_team else 'Unknown',
                'match_date': match.match_date.isoformat(),
                'status': match.status,
            }
            
            # Add odds if available
            for odds in odds_list:
                if odds['home_team'] == match_info['home_team'] and odds['away_team'] == match_info['away_team']:
                    match_info['odds'] = {
                        'home': odds['home_odds'],
                        'draw': odds['draw_odds'],
                        'away': odds['away_odds']
                    }
                    match_info['probabilities'] = {
                        'home': odds['home_probability'],
                        'draw': odds['draw_probability'],
                        'away': odds['away_probability']
                    }
                    break
            
            matches_data.append(match_info)
        
        return jsonify(matches_data), 200
        
    finally:
        session.close()


@app.route('/api/predictions', methods=['GET'])
@token_required
def get_predictions():
    """Get user's predictions"""
    session = SessionLocal()
    
    try:
        predictions = session.query(UserPrediction).filter(
            UserPrediction.user_id == request.user_id
        ).order_by(UserPrediction.created_at.desc()).all()
        
        predictions_data = []
        for pred in predictions:
            predictions_data.append({
                'id': pred.id,
                'match_id': pred.match_id,
                'prediction': pred.prediction,
                'confidence': pred.confidence,
                'actual_result': pred.actual_result,
                'is_correct': pred.is_correct,
                'created_at': pred.created_at.isoformat()
            })
        
        return jsonify(predictions_data), 200
        
    finally:
        session.close()


@app.route('/api/bets', methods=['GET'])
@token_required
def get_bets():
    """Get user's bets"""
    session = SessionLocal()
    
    try:
        bets = session.query(UserBet).filter(
            UserBet.user_id == request.user_id
        ).order_by(UserBet.placed_at.desc()).all()
        
        bets_data = []
        for bet in bets:
            bets_data.append({
                'id': bet.id,
                'match_id': bet.match_id,
                'outcome': bet.outcome,
                'stake': bet.stake,
                'odds': bet.odds,
                'status': bet.status,
                'profit_loss': bet.profit_loss,
                'roi_percent': bet.roi_percent,
                'placed_at': bet.placed_at.isoformat()
            })
        
        return jsonify(bets_data), 200
        
    finally:
        session.close()


@app.route('/api/place-bet', methods=['POST'])
@token_required
def place_bet():
    """Place a new bet"""
    data = request.get_json()
    
    match_id = data.get('match_id')
    outcome = data.get('outcome')  # home, draw, away
    stake = data.get('stake')
    odds = data.get('odds')
    
    if not all([match_id, outcome, stake, odds]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if outcome not in ['home', 'draw', 'away']:
        return jsonify({'error': 'Invalid outcome'}), 400
    
    session = SessionLocal()
    
    try:
        # Get user
        user = session.query(User).filter(User.id == request.user_id).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Check balance
        if user.balance < stake:
            return jsonify({'error': 'Insufficient balance'}), 400
        
        # Create bet
        bet = UserBet(
            user_id=user.id,
            match_id=match_id,
            outcome=outcome,
            stake=stake,
            odds=odds,
            status='pending'
        )
        
        # Deduct from balance
        user.balance -= stake
        user.bets_placed += 1
        
        session.add(bet)
        session.commit()
        
        return jsonify({
            'id': bet.id,
            'status': 'pending',
            'user_balance': user.balance
        }), 201
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


# ==================== DEMO DATA ====================

@app.route('/api/demo/predictions', methods=['GET'])
def demo_predictions():
    """Get demo predictions"""
    demo_data = [
        {
            'id': 1,
            'match': 'Arsenal vs Chelsea',
            'prediction': 'Home Win',
            'confidence': 0.72,
            'odds': 1.85,
            'expected_value': '+8.5%',
            'status': 'pending'
        },
        {
            'id': 2,
            'match': 'Man City vs Liverpool',
            'prediction': 'Draw',
            'confidence': 0.61,
            'odds': 3.20,
            'expected_value': '+5.2%',
            'status': 'pending'
        },
        {
            'id': 3,
            'match': 'Man United vs Tottenham',
            'prediction': 'Home Win',
            'confidence': 0.68,
            'odds': 2.05,
            'expected_value': '+6.1%',
            'status': 'pending'
        },
    ]
    return jsonify(demo_data), 200


@app.route('/api/demo/stats', methods=['GET'])
def demo_stats():
    """Get demo statistics"""
    demo_stats = {
        'total_bets': 125,
        'bets_won': 87,
        'win_rate': 0.696,
        'total_profit': 1250.50,
        'roi': '25.01%',
        'accuracy': 0.692,
        'avg_odds': 2.15
    }
    return jsonify(demo_stats), 200


# ==================== STATIC FILES ====================

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(app.static_folder, filename)


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error'}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
