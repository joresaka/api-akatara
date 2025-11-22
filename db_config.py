import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'forcasting_app'
}

def get_db_connection():
    """Buka koneksi baru per request"""
    return mysql.connector.connect(**DB_CONFIG)
