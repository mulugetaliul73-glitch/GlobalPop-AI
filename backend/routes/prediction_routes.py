"""
=================================================================
GLOBALPOP-AI - PREDICTION ROUTES
=================================================================
"""

from flask import jsonify, request, Blueprint
from db_config import get_xampp_connection
from datetime import datetime
import random

prediction_bp = Blueprint('prediction', __name__, url_prefix='/api/predictions')

@prediction_bp.route('/history', methods=['GET'])
def get_prediction_history():
    try:
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM predictions ORDER BY timestamp DESC LIMIT 50")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({"status": "success", "count": len(data), "data": data})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@prediction_bp.route('/batch', methods=['POST'])
def batch_predict():
    data = request.get_json()
    locations = data.get('locations', [])
    
    if not locations:
        return jsonify({"status": "error", "message": "No locations provided"}), 400
    
    results = []
    for loc in locations:
        results.append({
            "location": loc,
            "population_estimate": random.randint(10000, 5000000),
            "confidence": round(random.uniform(0.70, 0.95), 2)
        })
    
    return jsonify({"status": "success", "count": len(results), "results": results})

print("✅ Prediction routes loaded")