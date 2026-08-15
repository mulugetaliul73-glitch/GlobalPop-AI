"""
=================================================================
GLOBALPOP-AI - API TEST SUITE
=================================================================
This script tests all API endpoints to ensure they are working
correctly. Run this after starting the Flask server.
=================================================================
"""

import requests
import json
import sys
import os
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 10
TEST_LOCATION = "Addis Ababa, Ethiopia"

# ================================================================
# TEST FUNCTIONS
# ================================================================

def print_header(title):
    """Print a formatted header"""
    print("=" * 70)
    print(f"🔍 {title}")
    print("=" * 70)

def print_result(success, message):
    """Print a formatted result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {message}")

def check_server():
    """Check if the server is running"""
    print_header("CHECKING SERVER STATUS")
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            print_result(True, f"Server is running: {data.get('name', 'Unknown')} v{data.get('version', 'N/A')}")
            return True
        else:
            print_result(False, f"Server returned status {response.status_code}")
            return False
    except requests.ConnectionError:
        print_result(False, "Server is not running. Start with: python app.py")
        return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/status
# ================================================================

def test_status():
    """Test the status endpoint"""
    print_header("TESTING /api/status")
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=TIMEOUT)
        data = response.json()
        
        if response.status_code == 200:
            print_result(True, f"Status: {data.get('status', 'N/A')}")
            print(f"   Name: {data.get('name', 'N/A')}")
            print(f"   Version: {data.get('version', 'N/A')}")
            print(f"   Environment: {data.get('environment', 'N/A')}")
            return True
        else:
            print_result(False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /health
# ================================================================

def test_health():
    """Test the health endpoint"""
    print_header("TESTING /health")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'healthy':
            print_result(True, f"Health: {data.get('status', 'N/A')}")
            print(f"   Uptime: {data.get('uptime', 'N/A')}")
            return True
        else:
            print_result(False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/test_db
# ================================================================

def test_db():
    """Test the database endpoint"""
    print_header("TESTING /api/test_db")
    try:
        response = requests.get(f"{BASE_URL}/api/test_db", timeout=TIMEOUT)
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'success':
            print_result(True, f"Database: {data.get('message', 'N/A')}")
            print(f"   Census Records: {data.get('records_census', 0)}")
            print(f"   Predictions: {data.get('records_predictions', 0)}")
            return True
        else:
            print_result(False, f"Error: {data.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/predict (POST)
# ================================================================

def test_predict():
    """Test the prediction endpoint"""
    print_header("TESTING /api/predict")
    try:
        response = requests.post(
            f"{BASE_URL}/api/predict",
            json={"location": TEST_LOCATION},
            timeout=TIMEOUT
        )
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'success':
            print_result(True, "Prediction generated successfully")
            print(f"   Location: {data.get('location', 'N/A')}")
            print(f"   Population: {data.get('population_formatted', 'N/A')}")
            print(f"   Confidence: {data.get('confidence_percent', 'N/A')}")
            print(f"   Processing Time: {data.get('processing_time_ms', 0)} ms")
            return True
        else:
            print_result(False, f"Error: {data.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/census (GET)
# ================================================================

def test_census():
    """Test the census endpoint"""
    print_header("TESTING /api/census")
    try:
        response = requests.get(f"{BASE_URL}/api/census", timeout=TIMEOUT)
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'success':
            print_result(True, f"Retrieved {data.get('count', 0)} census records")
            print(f"   Total Records: {data.get('total', 0)}")
            return True
        else:
            print_result(False, f"Error: {data.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/stats
# ================================================================

def test_stats():
    """Test the stats endpoint"""
    print_header("TESTING /api/stats")
    try:
        response = requests.get(f"{BASE_URL}/api/stats", timeout=TIMEOUT)
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'success':
            stats = data.get('stats', {})
            print_result(True, "Statistics retrieved successfully")
            print(f"   Predictions: {stats.get('predictions', 0)}")
            print(f"   Census Records: {stats.get('census_records', 0)}")
            print(f"   Model Accuracy: {stats.get('model_accuracy', 0) * 100:.1f}%")
            return True
        else:
            print_result(False, f"Error: {data.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/history
# ================================================================

def test_history():
    """Test the history endpoint"""
    print_header("TESTING /api/history")
    try:
        response = requests.get(f"{BASE_URL}/api/history", timeout=TIMEOUT)
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'success':
            print_result(True, f"Retrieved {data.get('count', 0)} history records")
            print(f"   Total Records: {data.get('total', 0)}")
            return True
        else:
            print_result(False, f"Error: {data.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/countries
# ================================================================

def test_countries():
    """Test the countries endpoint"""
    print_header("TESTING /api/countries")
    try:
        response = requests.get(f"{BASE_URL}/api/countries", timeout=TIMEOUT)
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'success':
            print_result(True, f"Retrieved {data.get('count', 0)} countries")
            return True
        else:
            print_result(False, f"Error: {data.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# TEST: /api/census/search
# ================================================================

def test_search():
    """Test the search endpoint"""
    print_header("TESTING /api/census/search")
    try:
        response = requests.get(
            f"{BASE_URL}/api/census/search?q=Ethiopia&limit=10",
            timeout=TIMEOUT
        )
        data = response.json()
        
        if response.status_code == 200 and data.get('status') == 'success':
            print_result(True, f"Search returned {data.get('count', 0)} results")
            return True
        else:
            print_result(False, f"Error: {data.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print_result(False, f"Error: {e}")
        return False

# ================================================================
# RUN ALL TESTS
# ================================================================

def run_all_tests():
    """Run all API tests"""
    print("\n" + "=" * 70)
    print("🌍 GLOBALPOP-AI API TEST SUITE")
    print("=" * 70)
    print(f"🕐 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📍 Base URL: {BASE_URL}")
    print("=" * 70 + "\n")
    
    # First check if server is running
    if not check_server():
        print("\n❌ Server is not running. Start it with: python app.py")
        return False
    
    print("\n")
    
    # List of all tests
    tests = [
        test_status,
        test_health,
        test_db,
        test_predict,
        test_census,
        test_stats,
        test_history,
        test_countries,
        test_search
    ]
    
    results = []
    for test in tests:
        result = test()
        results.append(result)
        print("\n" + "-" * 40 + "\n")
    
    # Summary
    passed = sum(results)
    total = len(results)
    
    print("=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {total - passed}")
    print(f"📈 Success Rate: {(passed / total) * 100:.1f}%")
    print("=" * 70)
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Your API is working perfectly.")
    else:
        print(f"⚠️ {total - passed} test(s) failed. Check the errors above.")
    print("=" * 70)
    
    return passed == total

# ================================================================
# MAIN ENTRY POINT
# ================================================================

if __name__ == "__main__":
    # Add backend to path for imports if needed
    backend_path = os.path.join(os.path.dirname(__file__), '..', 'backend')
    if os.path.exists(backend_path):
        sys.path.insert(0, backend_path)
    
    run_all_tests()