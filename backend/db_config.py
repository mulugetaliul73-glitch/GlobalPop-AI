"""
=================================================================
GLOBALPOP-AI - DATABASE CONFIGURATION
=================================================================
Handles MySQL connection using XAMPP default settings.
No password required (XAMPP default).
=================================================================
"""

import mysql.connector
from mysql.connector import Error
import os
import time
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables (optional)
load_dotenv()

# Global connection pool settings
CONFIG = {
    'host': os.getenv('MYSQL_HOST', '127.0.0.1'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'globalpop_db'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'pool_name': 'globalpop_pool',
    'pool_size': 5,
    'pool_reset_session': True,
    'autocommit': False,
    'use_pure': True
}

# Connection statistics
connection_stats = {
    'total_connections': 0,
    'successful_connections': 0,
    'failed_connections': 0,
    'last_connection_time': None,
    'last_error': None
}


def get_xampp_connection():
    """
    Establishes a connection to XAMPP MySQL database.
    Default: Host=127.0.0.1, User=root, Password= (EMPTY!)
    Returns a connection object or None if connection fails.
    """
    connection_stats['total_connections'] += 1
    
    try:
        connection = mysql.connector.connect(
            host=CONFIG['host'],
            user=CONFIG['user'],
            password=CONFIG['password'],
            database=CONFIG['database'],
            port=CONFIG['port'],
            pool_name=CONFIG['pool_name'],
            pool_size=CONFIG['pool_size'],
            use_pure=CONFIG['use_pure']
        )
        
        if connection.is_connected():
            db_info = connection.get_server_info()
            connection_id = connection.connection_id
            print(f"✅ MySQL Connected | Server: {db_info} | Connection ID: {connection_id}")
            
            connection_stats['successful_connections'] += 1
            connection_stats['last_connection_time'] = datetime.now()
            
            return connection
            
    except Error as e:
        error_msg = str(e)
        connection_stats['failed_connections'] += 1
        connection_stats['last_error'] = error_msg
        
        print(f"❌ MySQL Error: {error_msg}")
        print("👉 Make sure MySQL is running in XAMPP Control Panel.")
        print("👉 Make sure database 'globalpop_db' exists in phpMyAdmin.")
        print("👉 Check if port 3306 is not blocked.")
        return None


def test_connection():
    """Quick test function to verify database connectivity"""
    print("=" * 60)
    print("🔍 TESTING MYSQL CONNECTION")
    print("=" * 60)
    
    conn = get_xampp_connection()
    
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            print(f"✅ MySQL Version: {version}")
            
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]
            print(f"✅ Active Database: {db_name}")
            
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            table_list = [t[0] for t in tables]
            print(f"✅ Tables Found: {', '.join(table_list) if table_list else 'None'}")
            
            cursor.close()
            conn.close()
            print("✅ All tests passed successfully!")
            return True
            
        except Error as e:
            print(f"❌ Test failed: {e}")
            return False
    else:
        print("❌ Connection failed - check XAMPP MySQL")
        return False


def get_connection_stats():
    """Return connection statistics"""
    return {
        'total_connections': connection_stats['total_connections'],
        'successful_connections': connection_stats['successful_connections'],
        'failed_connections': connection_stats['failed_connections'],
        'success_rate': round(
            connection_stats['successful_connections'] / 
            max(connection_stats['total_connections'], 1) * 100, 2
        ),
        'last_connection_time': str(connection_stats['last_connection_time']),
        'last_error': connection_stats['last_error']
    }


if __name__ == "__main__":
    # Run the test when this file is executed directly
    print("=" * 60)
    print("🌍 GLOBALPOP-AI DATABASE TEST")
    print("=" * 60)
    test_connection()
    print("\n📊 Connection Statistics:")
    for key, value in get_connection_stats().items():
        print(f"  {key}: {value}")