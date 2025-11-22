from flask import Blueprint, request, jsonify, current_app
import mysql.connector
from db_config import get_db_connection

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return '', 204

    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': 'Username dan password diperlukan'}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admins WHERE username=%s AND password=%s",
                       (username, password))
        admin = cursor.fetchone()
        if admin:
            return jsonify({'message': 'Login berhasil',
                            'user': {'username': admin['username']}})
        return jsonify({'message': 'Username atau password salah'}), 401
    except mysql.connector.Error as err:
        print("Error saat query database:", err)
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
