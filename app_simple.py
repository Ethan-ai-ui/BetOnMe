"""
Simplified BetOnMe Flask app - no ML dependencies
"""
from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
from pathlib import Path
import os

# Initialize Flask app
app = Flask(
    __name__,
    template_folder=str(Path(__file__).parent / 'src' / 'api' / 'templates'),
    static_folder=str(Path(__file__).parent / 'src' / 'api' / 'static')
)
CORS(app)

@app.route("/")
def index():
    """Serve the main dashboard"""
    return render_template('index.html')

@app.route("/static/<path:filename>")
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(app.static_folder, filename)

@app.route("/health")
def health():
    """Health check"""
    return {"status": "ok"}

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("\n" + "="*50)
    print("  BetOnMe - Premier League Predictions")
    print("="*50)
    print(f"\n[OK] Server starting on http://localhost:{port}")
    print("[OK] Open your browser to see the dashboard")
    print("\n")
    app.run(debug=True, host='0.0.0.0', port=port, use_reloader=False)
