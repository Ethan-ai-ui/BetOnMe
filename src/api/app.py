"""
REST API for BetOnMe prediction system
"""
import logging
from flask import Flask, jsonify, request, render_template, send_from_directory
from flask_cors import CORS
from datetime import datetime
from typing import Dict, List
from pathlib import Path

from src.database.models import init_db
from src.logging.tracker import setup_logging, PredictionTracker

logger = setup_logging("api")

# Initialize Flask app
app = Flask(
    __name__,
    template_folder=str(Path(__file__).parent / 'templates'),
    static_folder=str(Path(__file__).parent / 'static')
)
CORS(app)

# Initialize database
init_db()

# Initialize tracker
tracker = PredictionTracker()


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }), 200


@app.route("/", methods=["GET"])
def index():
    """Serve the main dashboard"""
    return render_template('index.html')


@app.route("/static/<path:filename>")
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(app.static_folder, filename)


@app.route("/health", methods=["GET"])


@app.route("/api/v1/matches/upcoming", methods=["GET"])
def get_upcoming_matches():
    """
    Get upcoming matches with predictions
    
    Query params:
    - days_ahead: Number of days to look ahead (default: 7)
    - min_confidence: Minimum confidence threshold (default: 0.5)
    """
    try:
        days_ahead = request.args.get("days_ahead", 7, type=int)
        min_confidence = request.args.get("min_confidence", 0.5, type=float)
        
        # TODO: Fetch from database
        upcoming_matches = []
        
        return jsonify({
            "success": True,
            "count": len(upcoming_matches),
            "matches": upcoming_matches
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching upcoming matches: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/v1/predictions/<match_id>", methods=["GET"])
def get_match_predictions(match_id):
    """Get predictions for a specific match"""
    try:
        # TODO: Fetch from database
        predictions = {
            "match_id": match_id,
            "home_team": "Arsenal",
            "away_team": "Chelsea",
            "predictions": {
                "home_win_prob": 0.55,
                "draw_prob": 0.30,
                "away_win_prob": 0.15
            },
            "confidence": 0.68,
            "recommended_bets": []
        }
        
        return jsonify({
            "success": True,
            "data": predictions
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching predictions for {match_id}: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/v1/bets/value", methods=["GET"])
def get_value_bets():
    """
    Get value bets (where model probability > bookmaker probability)
    
    Query params:
    - min_ev: Minimum expected value (default: 0.05)
    - sort_by: Sort by "ev" or "probability" (default: "ev")
    """
    try:
        min_ev = request.args.get("min_ev", 0.05, type=float)
        sort_by = request.args.get("sort_by", "ev", type=str)
        
        # TODO: Fetch from database and calculate value bets
        value_bets = []
        
        return jsonify({
            "success": True,
            "count": len(value_bets),
            "bets": value_bets
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching value bets: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/v1/bets/place", methods=["POST"])
def place_bet():
    """Place a bet"""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ["match_id", "outcome", "stake", "odds"]
        if not all(field in data for field in required_fields):
            return jsonify({
                "success": False,
                "error": "Missing required fields"
            }), 400
        
        # TODO: Place bet in database
        bet_id = "bet_" + datetime.utcnow().isoformat()
        
        return jsonify({
            "success": True,
            "bet_id": bet_id,
            "message": "Bet placed successfully"
        }), 201
    
    except Exception as e:
        logger.error(f"Error placing bet: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/v1/history/predictions", methods=["GET"])
def get_prediction_history():
    """Get prediction history"""
    try:
        match_id = request.args.get("match_id", None)
        limit = request.args.get("limit", 100, type=int)
        
        history = tracker.get_prediction_history(match_id)[-limit:]
        
        return jsonify({
            "success": True,
            "count": len(history),
            "history": history
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching prediction history: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/v1/history/bets", methods=["GET"])
def get_bet_history():
    """Get betting history"""
    try:
        match_id = request.args.get("match_id", None)
        limit = request.args.get("limit", 100, type=int)
        
        history = tracker.get_bet_history(match_id)[-limit:]
        
        return jsonify({
            "success": True,
            "count": len(history),
            "history": history
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching bet history: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/v1/stats/performance", methods=["GET"])
def get_performance_stats():
    """Get betting performance statistics"""
    try:
        # TODO: Calculate stats from database
        stats = {
            "total_bets": 0,
            "bets_won": 0,
            "bets_lost": 0,
            "win_rate": 0,
            "total_return": 0,
            "roi_percent": 0,
            "sharpe_ratio": 0,
            "max_drawdown": 0
        }
        
        return jsonify({
            "success": True,
            "stats": stats
        }), 200
    
    except Exception as e:
        logger.error(f"Error calculating performance stats: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/v1/models", methods=["GET"])
def get_available_models():
    """Get list of available prediction models"""
    try:
        models = [
            {
                "name": "Logistic Regression",
                "id": "logistic_regression",
                "description": "Simple and interpretable model",
                "accuracy": 0.0  # TODO: Get from database
            },
            {
                "name": "XGBoost",
                "id": "xgboost",
                "description": "Gradient boosting model with high accuracy",
                "accuracy": 0.0
            },
            {
                "name": "Poisson",
                "id": "poisson",
                "description": "Goal-based model using Poisson distribution",
                "accuracy": 0.0
            },
            {
                "name": "Ensemble",
                "id": "ensemble",
                "description": "Combination of all models",
                "accuracy": 0.0
            }
        ]
        
        return jsonify({
            "success": True,
            "models": models
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching models: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "success": False,
        "error": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500


if __name__ == "__main__":
    logger.info("Starting BetOnMe API...")
    app.run(host="0.0.0.0", port=5000, debug=True)
