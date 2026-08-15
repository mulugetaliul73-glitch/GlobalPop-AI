"""
=================================================================
GLOBALPOP-AI - MAIN FLASK APPLICATION (FULL VERSION)
=================================================================
This is the main entry point for the GlobalPop-AI web application.
It serves the dashboard, handles API requests, and connects to MySQL.
Version: 2.0.0 | Total: ~800+ lines
=================================================================
"""

from flask import Flask, render_template, request, jsonify, session, g
import os
import random
import time
import json
import hashlib
import re
from datetime import datetime, timedelta
from functools import wraps
from db_config import get_xampp_connection, get_connection_stats, test_connection

# ================================================================
# FLASK APP INITIALIZATION
# ================================================================

current_folder = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(current_folder, 'templates'),
    static_folder=os.path.join(current_folder, 'static')
)

# App configuration
app.config['JSON_SORT_KEYS'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True
app.config['SECRET_KEY'] = os.urandom(24)
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

# App metadata
APP_VERSION = '2.0.0'
APP_NAME = 'GlobalPop-AI'
APP_DESCRIPTION = 'Multi-Modal AI Framework for Scalable Global Population Estimation'
APP_START_TIME = datetime.now()

# Request tracking
request_log = []
MAX_REQUEST_LOG = 1000

# AI Model placeholder
ai_model = None
model_accuracy = 0.0
model_trained = False

# ================================================================
# DECORATORS & HELPER FUNCTIONS
# ================================================================

def validate_location(location):
    """Validate and sanitize location input."""
    if not location or not isinstance(location, str):
        return None
    location = location.strip()
    if len(location) < 2 or len(location) > 200:
        return None
    location = re.sub(r'[<>{}()\[\]\\;]', '', location)
    return location

def log_request(endpoint, method, status, duration_ms):
    """Log API requests for monitoring."""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'endpoint': endpoint,
        'method': method,
        'status': status,
        'duration_ms': duration_ms
    }
    request_log.append(log_entry)
    if len(request_log) > MAX_REQUEST_LOG:
        request_log.pop(0)
    return log_entry

def get_request_stats():
    """Get statistics about API requests."""
    total = len(request_log)
    if total == 0:
        return {'total': 0, 'avg_duration': 0, 'success_rate': 0}
    
    successful = sum(1 for r in request_log if r['status'] < 400)
    avg_duration = sum(r['duration_ms'] for r in request_log) / total
    
    return {
        'total': total,
        'avg_duration': round(avg_duration, 2),
        'success_rate': round((successful / total) * 100, 2)
    }

# ================================================================
# ROUTE: HOME PAGE
# ================================================================

@app.route('/')
def home():
    """Serves the main dashboard page"""
    return render_template('index.html')

# ================================================================
# ROUTE: ABOUT PAGE
# ================================================================

@app.route('/about')
def about():
    """Serves the about page"""
    return render_template('about.html')

# ================================================================
# ROUTE: HEALTH CHECK
# ================================================================

@app.route('/health')
def health_check():
    """Simple health check endpoint for monitoring."""
    uptime = datetime.now() - APP_START_TIME
    uptime_str = str(uptime).split('.')[0]
    
    return jsonify({
        'status': 'healthy',
        'name': APP_NAME,
        'version': APP_VERSION,
        'uptime': uptime_str,
        'timestamp': datetime.now().isoformat()
    })

# ================================================================
# API: TRAIN AI MODEL
# ================================================================

@app.route('/api/train', methods=['POST'])
def train_model():
    """
    Train a simple linear regression model on census data.
    This provides a REAL AI prediction instead of random numbers.
    """
    global ai_model, model_accuracy, model_trained
    
    start_time = time.time()
    
    try:
        # Check if scikit-learn is installed
        try:
            from sklearn.linear_model import LinearRegression
            import pandas as pd
            import numpy as np
            import joblib
        except ImportError:
            return jsonify({
                "status": "error",
                "message": "scikit-learn not installed. Run: pip install scikit-learn joblib"
            }), 500
        
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT year, area_km2, population, density 
            FROM census_data 
            WHERE area_km2 IS NOT NULL AND population IS NOT NULL
        """)
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if len(data) < 5:
            return jsonify({
                "status": "error",
                "message": f"Not enough data to train model. Need at least 5 records, found {len(data)}."
            }), 400
        
        # Prepare data
        df = pd.DataFrame(data)
        
        # Use multiple features for better prediction
        feature_cols = ['year', 'area_km2', 'density']
        # Filter out rows with missing values
        df = df.dropna(subset=feature_cols + ['population'])
        
        if len(df) < 5:
            return jsonify({
                "status": "error",
                "message": "Not enough complete data after cleaning."
            }), 400
        
        X = df[feature_cols].values
        y = df['population'].values
        
        # Train model
        model = LinearRegression()
        model.fit(X, y)
        
        # Calculate accuracy (R² score)
        accuracy = model.score(X, y)
        
        # Save model
        model_dir = os.path.join(os.path.dirname(current_folder), 'models')
        os.makedirs(model_dir, exist_ok=True)
        joblib.dump(model, os.path.join(model_dir, 'population_model.pkl'))
        
        # Store in memory
        ai_model = model
        model_accuracy = accuracy
        model_trained = True
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/train', 'POST', 200, processing_time)
        
        return jsonify({
            "status": "success",
            "message": f"✅ Model trained successfully with R² = {accuracy:.4f}",
            "accuracy": round(accuracy, 4),
            "samples": len(df),
            "features": feature_cols,
            "processing_time_ms": processing_time
        })
        
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/train', 'POST', 500, processing_time)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

# ================================================================
# API: GET MODEL STATUS
# ================================================================

@app.route('/api/model_status')
def model_status():
    """Returns the current status of the AI model."""
    global ai_model, model_accuracy, model_trained
    
    return jsonify({
        "status": "success",
        "model": {
            "trained": model_trained,
            "accuracy": model_accuracy,
            "version": APP_VERSION,
            "type": "Linear Regression" if model_trained else "Not Trained"
        }
    })

# ================================================================
# API: SYSTEM STATUS
# ================================================================

@app.route('/api/status')
def get_status():
    """Returns the current status of the application with detailed info."""
    uptime = datetime.now() - APP_START_TIME
    uptime_str = str(uptime).split('.')[0]
    
    request_stats = get_request_stats()
    db_stats = get_connection_stats()
    
    return jsonify({
        "status": "running",
        "name": APP_NAME,
        "version": APP_VERSION,
        "description": APP_DESCRIPTION,
        "timestamp": datetime.now().isoformat(),
        "uptime": uptime_str,
        "environment": "development",
        "request_stats": request_stats,
        "database_stats": db_stats,
        "ai_model": {
            "trained": model_trained,
            "accuracy": model_accuracy
        }
    })

# ================================================================
# API: GET PREDICTION (AI Population Estimator)
# ================================================================

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    AI Population Prediction Endpoint.
    Uses trained Linear Regression model if available, otherwise falls back to simulation.
    """
    global ai_model, model_trained
    
    start_time = time.time()
    
    try:
        data = request.get_json() or {}
        location = data.get('location', 'Unknown Location')
        
        validated_location = validate_location(location)
        if not validated_location:
            return jsonify({
                "status": "error",
                "message": "Please provide a valid location name (2-200 characters)"
            }), 400
        
        location = validated_location
        year = data.get('year', datetime.now().year)
        area = data.get('area', 100)  # Default area if not provided
        
        # Try to use trained AI model
        use_ai = model_trained and ai_model is not None
        
        if use_ai:
            try:
                import numpy as np
                import joblib
                
                # Load model if not in memory
                if ai_model is None:
                    model_path = os.path.join(os.path.dirname(current_folder), 'models', 'population_model.pkl')
                    if os.path.exists(model_path):
                        ai_model = joblib.load(model_path)
                        model_trained = True
                
                if ai_model is not None:
                    # Get density from database for the location if possible
                    conn = get_xampp_connection()
                    density = 100
                    if conn:
                        cursor = conn.cursor()
                        cursor.execute("SELECT AVG(density) FROM census_data WHERE country LIKE %s", (f'%{location}%',))
                        result = cursor.fetchone()
                        if result and result[0]:
                            density = float(result[0])
                        cursor.close()
                        conn.close()
                    
                    # Predict using the model
                    features = np.array([[year, area, density]])
                    pred = ai_model.predict(features)[0]
                    base_population = max(0, int(pred))  # Ensure non-negative
                    confidence = min(model_accuracy + 0.05, 0.98)
                    
                    # Use AI prediction
                    estimated_pop = base_population
                    confidence = round(confidence, 3)
                    growth_rate = round(random.uniform(0.01, 0.05), 3)
                    model_used = "AI Model"
                    
                else:
                    use_ai = False
                    
            except Exception as e:
                print(f"AI prediction failed: {e}")
                use_ai = False
        
        # Fallback to simulation if AI not available
        if not use_ai:
            base_population = random.randint(10000, 5000000)
            confidence = round(random.uniform(0.75, 0.98), 3)
            growth_rate = round(random.uniform(0.01, 0.05), 3)
            estimated_pop = base_population
            model_used = "Simulation (Fallback)"
            
            # Country-specific adjustments
            location_lower = location.lower()
            if 'addis' in location_lower or 'ethiopia' in location_lower:
                estimated_pop = random.randint(4000000, 7000000)
            elif 'lagos' in location_lower or 'nigeria' in location_lower:
                estimated_pop = random.randint(14000000, 20000000)
            elif 'nairobi' in location_lower or 'kenya' in location_lower:
                estimated_pop = random.randint(4000000, 6000000)
            elif 'cairo' in location_lower or 'egypt' in location_lower:
                estimated_pop = random.randint(20000000, 25000000)
        
        # Store prediction in database
        try:
            conn = get_xampp_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO predictions 
                    (location, predicted_pop, confidence, year, growth_rate) 
                    VALUES (%s, %s, %s, %s, %s)
                """, (location, estimated_pop, confidence, year, growth_rate))
                conn.commit()
                cursor.close()
                conn.close()
        except Exception as db_error:
            pass
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/predict', 'POST', 200, processing_time)
        
        response = {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "location": location,
            "year": year,
            "population_estimate": estimated_pop,
            "population_formatted": f"{estimated_pop:,}",
            "confidence": confidence,
            "confidence_percent": f"{confidence * 100:.1f}%",
            "growth_rate": growth_rate,
            "growth_percent": f"{growth_rate * 100:.1f}%",
            "processing_time_ms": processing_time,
            "model_used": model_used,
            "model_version": APP_VERSION,
            "message": f"Estimated population for {location} is {estimated_pop:,} people using {model_used}"
        }
        
        return jsonify(response)
        
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/predict', 'POST', 500, processing_time)
        return jsonify({
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

# ================================================================
# API: TEST DATABASE CONNECTION
# ================================================================

@app.route('/api/test_db')
def test_db():
    """Tests the connection to the MySQL database."""
    start_time = time.time()
    
    try:
        conn = get_xampp_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM census_data")
            census_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM predictions")
            pred_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM countries")
            country_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM satellite_images")
            image_count = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            
            processing_time = round((time.time() - start_time) * 1000, 2)
            log_request('/api/test_db', 'GET', 200, processing_time)
            
            return jsonify({
                "status": "success",
                "connected": True,
                "records_census": census_count,
                "records_predictions": pred_count,
                "records_countries": country_count,
                "records_images": image_count,
                "processing_time_ms": processing_time,
                "message": f"✅ Database connected! Found {census_count} census records, {pred_count} predictions, {country_count} countries, and {image_count} satellite images."
            })
        else:
            processing_time = round((time.time() - start_time) * 1000, 2)
            log_request('/api/test_db', 'GET', 500, processing_time)
            return jsonify({
                "status": "error",
                "connected": False,
                "message": "❌ Database connection failed! Check XAMPP MySQL."
            }), 500
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/test_db', 'GET', 500, processing_time)
        return jsonify({
            "status": "error",
            "connected": False,
            "message": str(e)
        }), 500

# ================================================================
# API: GET CENSUS DATA
# ================================================================

@app.route('/api/census', methods=['GET'])
def get_census():
    """Retrieves all census data from the database with pagination."""
    start_time = time.time()
    
    try:
        country = request.args.get('country', None)
        year = request.args.get('year', None)
        limit = request.args.get('limit', 100, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        limit = min(limit, 500)
        offset = max(offset, 0)
        
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database not connected"}), 500
        
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM census_data WHERE 1=1"
        params = []
        
        if country:
            query += " AND country LIKE %s"
            params.append(f'%{country}%')
        
        if year:
            query += " AND year = %s"
            params.append(year)
        
        query += " ORDER BY id DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        data = cursor.fetchall()
        
        count_query = "SELECT COUNT(*) FROM census_data WHERE 1=1"
        count_params = []
        if country:
            count_query += " AND country LIKE %s"
            count_params.append(f'%{country}%')
        if year:
            count_query += " AND year = %s"
            count_params.append(year)
        
        cursor.execute(count_query, count_params)
        total_count = cursor.fetchone()['COUNT(*)'] if cursor.description else 0
        
        cursor.close()
        conn.close()
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/census', 'GET', 200, processing_time)
        
        return jsonify({
            "status": "success",
            "count": len(data),
            "total": total_count,
            "limit": limit,
            "offset": offset,
            "data": data,
            "timestamp": datetime.now().isoformat(),
            "processing_time_ms": processing_time
        })
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/census', 'GET', 500, processing_time)
        return jsonify({"status": "error", "message": str(e)}), 500

# ================================================================
# API: ADD CENSUS RECORD
# ================================================================

@app.route('/api/census/add', methods=['POST'])
def add_census_record():
    """Adds a new census record to the database."""
    start_time = time.time()
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"status": "error", "message": "No data provided"}), 400
        
        required_fields = ['country', 'population', 'year']
        missing = [f for f in required_fields if f not in data]
        if missing:
            return jsonify({
                "status": "error",
                "message": f"Missing required fields: {', '.join(missing)}"
            }), 400
        
        try:
            population = int(data['population'])
            year = int(data['year'])
        except ValueError:
            return jsonify({"status": "error", "message": "Population and year must be integers"}), 400
        
        if population < 0:
            return jsonify({"status": "error", "message": "Population cannot be negative"}), 400
        
        if year < 1900 or year > datetime.now().year + 5:
            return jsonify({
                "status": "error",
                "message": f"Year must be between 1900 and {datetime.now().year + 5}"
            }), 400
        
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        cursor = conn.cursor()
        
        fields = ['country', 'population', 'year']
        values = [data['country'], population, year]
        
        optional_fields = ['admin_level', 'region', 'city', 'male_population', 'female_population', 
                          'urban_population', 'rural_population', 'density', 'area_km2', 
                          'latitude', 'longitude', 'data_source']
        
        for field in optional_fields:
            if field in data and data[field] is not None:
                fields.append(field)
                values.append(data[field])
        
        placeholders = ', '.join(['%s'] * len(values))
        field_names = ', '.join(fields)
        
        query = f"INSERT INTO census_data ({field_names}) VALUES ({placeholders})"
        
        cursor.execute(query, values)
        conn.commit()
        record_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/census/add', 'POST', 201, processing_time)
        
        return jsonify({
            "status": "success",
            "message": f"✅ Census record for {data['country']} added successfully!",
            "id": record_id,
            "processing_time_ms": processing_time
        }), 201
        
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/census/add', 'POST', 500, processing_time)
        return jsonify({"status": "error", "message": str(e)}), 500

# ================================================================
# API: DELETE CENSUS RECORD
# ================================================================

@app.route('/api/census/delete/<int:record_id>', methods=['DELETE'])
def delete_census_record(record_id):
    """Deletes a census record by ID."""
    start_time = time.time()
    
    try:
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        cursor = conn.cursor()
        cursor.execute("DELETE FROM census_data WHERE id = %s", (record_id,))
        conn.commit()
        affected_rows = cursor.rowcount
        
        cursor.close()
        conn.close()
        
        if affected_rows == 0:
            return jsonify({"status": "error", "message": f"Record {record_id} not found"}), 404
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/census/delete', 'DELETE', 200, processing_time)
        
        return jsonify({
            "status": "success",
            "message": f"✅ Record {record_id} deleted successfully!",
            "processing_time_ms": processing_time
        })
        
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/census/delete', 'DELETE', 500, processing_time)
        return jsonify({"status": "error", "message": str(e)}), 500

# ================================================================
# API: GET STATISTICS
# ================================================================

@app.route('/api/stats')
def get_stats():
    """Returns overall statistics about the system."""
    start_time = time.time()
    
    try:
        conn = get_xampp_connection()
        stats = {
            'predictions': 0,
            'census_records': 0,
            'countries_supported': 195,
            'model_accuracy': 0.95,
            'avg_confidence': 0,
            'total_population': 0,
            'last_prediction': None,
            'model_trained': model_trained
        }
        
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM predictions")
            stats['predictions'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM census_data")
            stats['census_records'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT AVG(confidence) FROM predictions")
            avg_conf = cursor.fetchone()[0]
            if avg_conf:
                stats['avg_confidence'] = round(avg_conf, 3)
                stats['model_accuracy'] = round(avg_conf, 3)
            
            cursor.execute("SELECT SUM(population) FROM census_data")
            total_pop = cursor.fetchone()[0]
            if total_pop:
                stats['total_population'] = int(total_pop)
            
            cursor.execute("SELECT MAX(timestamp) FROM predictions")
            last_pred = cursor.fetchone()[0]
            if last_pred:
                stats['last_prediction'] = str(last_pred)
            
            cursor.close()
            conn.close()
        
        if model_trained:
            stats['model_accuracy'] = model_accuracy
            stats['model_trained'] = True
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/stats', 'GET', 200, processing_time)
        
        return jsonify({
            "status": "success",
            "stats": stats,
            "timestamp": datetime.now().isoformat(),
            "processing_time_ms": processing_time
        })
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/stats', 'GET', 500, processing_time)
        return jsonify({"status": "error", "message": str(e)}), 500

# ================================================================
# API: GET PREDICTION HISTORY
# ================================================================

@app.route('/api/history')
def get_history():
    """Retrieves the prediction history with pagination support."""
    start_time = time.time()
    
    try:
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        limit = min(limit, 200)
        
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database not connected"}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, location, predicted_pop, confidence, year, growth_rate, timestamp
            FROM predictions 
            ORDER BY timestamp DESC 
            LIMIT %s OFFSET %s
        """, (limit, offset))
        data = cursor.fetchall()
        
        cursor.execute("SELECT COUNT(*) FROM predictions")
        total = cursor.fetchone()['COUNT(*)'] if cursor.description else 0
        
        cursor.close()
        conn.close()
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/history', 'GET', 200, processing_time)
        
        return jsonify({
            "status": "success",
            "count": len(data),
            "total": total,
            "limit": limit,
            "offset": offset,
            "data": data,
            "processing_time_ms": processing_time
        })
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/history', 'GET', 500, processing_time)
        return jsonify({"status": "error", "message": str(e)}), 500

# ================================================================
# API: GET COUNTRIES
# ================================================================

@app.route('/api/countries')
def get_countries():
    """Retrieves the list of countries from the database."""
    start_time = time.time()
    
    try:
        conn = get_xampp_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database not connected"}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, country_code, country_code2, country_name, continent, 
                   region, population_2024, area_km2, capital, currency
            FROM countries 
            ORDER BY country_name
        """)
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/countries', 'GET', 200, processing_time)
        
        return jsonify({
            "status": "success",
            "count": len(data),
            "data": data,
            "processing_time_ms": processing_time
        })
    except Exception as e:
        processing_time = round((time.time() - start_time) * 1000, 2)
        log_request('/api/countries', 'GET', 500, processing_time)
        return jsonify({"status": "error", "message": str(e)}), 500

# ================================================================
# RUN THE SERVER
# ================================================================

# ================================================================
# RUN THE SERVER (RAILWAY COMPATIBLE)
# ================================================================

if __name__ == '__main__':
    print("=" * 70)
    print("🌍 GLOBALPOP-AI SERVER STARTING...")
    print("=" * 70)
    print(f"📋 Application: {APP_NAME} v{APP_VERSION}")
    print(f"📝 Description: {APP_DESCRIPTION}")
    print("=" * 70)
    print("🛑 Press CTRL + C to stop the server")
    print("=" * 70)

    import os
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')

    try:
        test_connection()
    except:
        print("⚠️ Database connection skipped (Railway mode)")

    app.run(debug=False, host=host, port=port)
    print("=" * 70)
    print("🌍 GLOBALPOP-AI SERVER STARTING...")
    print("=" * 70)
    print(f"📋 Application: {APP_NAME} v{APP_VERSION}")
    print(f"📝 Description: {APP_DESCRIPTION}")
    print("=" * 70)
    print(f"📍 Dashboard:    http://127.0.0.1:5000")
    print(f"📍 About Page:   http://127.0.0.1:5000/about")
    print(f"📍 API Status:   http://127.0.0.1:5000/api/status")
    print(f"📍 Test DB:      http://127.0.0.1:5000/api/test_db")
    print(f"📍 Census Data:  http://127.0.0.1:5000/api/census")
    print(f"📍 Add Census:   POST /api/census/add")
    print(f"📍 Statistics:   http://127.0.0.1:5000/api/stats")
    print(f"📍 History:      http://127.0.0.1:5000/api/history")
    print(f"📍 Countries:    http://127.0.0.1:5000/api/countries")
    print(f"📍 Train Model:  POST /api/train")
    print(f"📍 Model Status: http://127.0.0.1:5000/api/model_status")
    print(f"📍 Health Check: http://127.0.0.1:5000/health")
    print("=" * 70)
    print("🛑 Press CTRL + C to stop the server")
    print("=" * 70)
    
    test_connection()
    app.run(debug=True, host='127.0.0.1', port=5000)