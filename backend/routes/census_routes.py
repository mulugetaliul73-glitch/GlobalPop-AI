"""
=================================================================
GLOBALPOP-AI - CENSUS ROUTES
=================================================================
"""

from flask import jsonify, request, Blueprint
import mysql.connector
from db_config import get_xampp_connection

census_bp = Blueprint('census', __name__, url_prefix='/api/census')

@census_bp.route('', methods=['GET'])
def get_all_census():
    try:
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM census_data ORDER BY id DESC LIMIT 100")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({"status": "success", "count": len(data), "data": data})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@census_bp.route('/add', methods=['POST'])
def add_census_record():
    data = request.get_json()
    
    required_fields = ['country', 'population', 'year']
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({"status": "error", "message": f"Missing: {', '.join(missing)}"}), 400
    
    try:
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO census_data (country, admin_level, population, year) VALUES (%s, %s, %s, %s)",
            (data['country'], data.get('admin_level', 'National'), data['population'], data['year'])
        )
        conn.commit()
        record_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({
            "status": "success",
            "message": f"✅ Census record for {data['country']} added!",
            "id": record_id
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@census_bp.route('/<country>', methods=['GET'])
def get_census_by_country(country):
    try:
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM census_data WHERE country = %s ORDER BY year DESC", (country,))
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({"status": "success", "count": len(data), "country": country, "data": data})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

print("✅ Census routes loaded")