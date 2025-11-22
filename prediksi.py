from flask import Blueprint, request, jsonify
import pandas as pd
import numpy as np
import mysql.connector
from datetime import datetime
from scipy.optimize import minimize
from db_config import get_db_connection   # atau from database import get_db_connection

prediksi_bp = Blueprint('prediksi_bp', __name__)

# ------------------ Helper Fungsi DES -----------------------
def double_exponential_smoothing(series, alpha, beta):
    n = len(series)
    if n < 2:
        return np.array([]), np.array([]), []
    L = np.zeros(n)
    T = np.zeros(n)
    forecasts = [0]*n
    L[0] = series[0]
    T[0] = series[1] - series[0]
    forecasts[0] = L[0]
    for t in range(1, n):
        forecasts[t] = L[t-1] + T[t-1]
        L[t] = alpha*series[t] + (1-alpha)*(L[t-1] + T[t-1])
        T[t] = beta*(L[t] - L[t-1]) + (1-beta)*T[t-1]
    return L, T, forecasts

def calculate_mape(series, forecasts):
    errors = []
    for i in range(1, len(series)):
        if series[i] != 0:
            errors.append(abs((series[i] - forecasts[i]) / series[i]))
    return np.mean(errors) if errors else 0.0

def optimize_des_params(series):
    def objective(params):
        a, b = params
        if not (0 < a < 1 and 0 < b < 1):
            return 1e9
        _, _, f = double_exponential_smoothing(series, a, b)
        return calculate_mape(series, f)
    res = minimize(objective, [0.1, 0.1], method='L-BFGS-B',
                   bounds=[(0.01,0.99),(0.01,0.99)])
    return (float(res.x[0]), float(res.x[1])) if res.success else (0.5, 0.5)

# ------------------ GET Semua Prediksi ----------------------
@prediksi_bp.route('/', methods=['GET'])
def get_all_prediksi():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM prediksi")
        rows = cursor.fetchall()
        for r in rows:
            if isinstance(r['tanggal'], datetime):
                r['tanggal'] = r['tanggal'].strftime('%Y-%m-%d')
        return jsonify(rows), 200
    except mysql.connector.Error as err:
        print(f"Error get prediksi: {err}")
        return jsonify({"message": "Gagal mengambil data prediksi."}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# ------------------ POST Prediksi DES -----------------------
@prediksi_bp.route('/predict', methods=['POST'])
def predict_des():
    conn = None
    try:
        data = request.get_json()
        kode_barang = data.get('kodeBarang')
        months_to_predict = int(data.get('months', 0))
        use_manual = data.get('useManualParams', False)
        manual_alpha = data.get('alpha')
        manual_beta = data.get('beta')
        if not kode_barang or months_to_predict <= 0:
            return jsonify({'error': 'Parameter tidak lengkap'}), 400

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT tanggal, SUM(jumlah) as total_jumlah
            FROM penjualan
            WHERE kode_barang = %s
            GROUP BY tanggal
            ORDER BY tanggal ASC
        """, (kode_barang,))
        penjualan = cursor.fetchall()
        cursor.close()

        if len(penjualan) < 2:
            return jsonify({'error': 'Data historis tidak cukup'}), 404

        df = pd.DataFrame(penjualan)
        df['total_jumlah'] = pd.to_numeric(df['total_jumlah'], errors='coerce')
        df.dropna(subset=['total_jumlah'], inplace=True)
        series = df['total_jumlah'].tolist()

        alpha, beta = (float(manual_alpha), float(manual_beta)) if use_manual and manual_alpha and manual_beta else optimize_des_params(series)

        L, T, forecasts = double_exponential_smoothing(series, alpha, beta)
        mape = calculate_mape(series, forecasts)

        prediction_table = []
        for i in range(len(series)):
            bulan = df['tanggal'].iloc[i].strftime('%B %Y')
            prediction_table.append({
                'bulan': bulan,
                'aktual': series[i],
                'level': float(L[i]),
                'trend': float(T[i])
            })

        error_table = []
        for i in range(1, len(series)):
            bulan = df['tanggal'].iloc[i].strftime('%B %Y')
            aktual = series[i]
            pred = forecasts[i]
            err = abs(aktual - pred)
            ape = (err / aktual) * 100 if aktual else 0
            error_table.append({
                'bulan': bulan,
                'aktual': aktual,
                'prediksi': float(pred),
                'error': float(err),
                'ape': float(ape)
            })

        # Ambil nama barang
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT nama FROM barang WHERE kode=%s", (kode_barang,))
        row = cursor.fetchone()
        cursor.close()
        nama_barang = row['nama'] if row else "Nama Barang Tidak Diketahui"

        # Prediksi ke depan
        forecasts_out = []
        last_L, last_T = L[-1], T[-1]
        for i in range(1, months_to_predict + 1):
            f_t = last_L + i * last_T
            forecasts_out.append({'month': f'Bulan ke-{len(series)+i}', 'forecast': max(0, float(f_t))})

        return jsonify({
            'alpha': alpha,
            'beta': beta,
            'mape': float(mape) * 100,
            'prediction_table': prediction_table,
            'error_table': error_table,
            'future_forecasts': forecasts_out,
            'barang_name': nama_barang
        }), 200

    except Exception as e:
        print(f"Error prediksi: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if conn: conn.close()
