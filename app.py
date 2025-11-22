from flask import Flask
from flask_cors import CORS

from auth_routes import auth_bp
from barang import barang_bp
from penjualan import penjualan_bp
from prediksi import prediksi_bp

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Tidak ada get_db_connection di sini lagi

app.register_blueprint(auth_bp, url_prefix='/api')
app.register_blueprint(barang_bp, url_prefix='/api')
app.register_blueprint(penjualan_bp, url_prefix='/api')
app.register_blueprint(prediksi_bp, url_prefix='/api')

if __name__ == '__main__':
    app.run(debug=True)
