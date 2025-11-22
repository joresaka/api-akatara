from flask import Blueprint, request, jsonify
import pandas as pd
import mysql.connector
from db_config import get_db_connection   # atau from database import get_db_connection

penjualan_bp = Blueprint('penjualan_bp', __name__)

def find_valid_column(df_columns, possible_names):
    norm = [c.lower().strip() for c in df_columns]
    for name in possible_names:
        if name in norm:
            return name
    return None

# --------------------- GET Semua Penjualan ------------------
@penjualan_bp.route('/penjualan', methods=['GET'])
def get_all_penjualan():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM penjualan")
        return jsonify(cursor.fetchall()), 200
    except mysql.connector.Error as err:
        print(f"Error saat mengambil data penjualan: {err}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Tambah Penjualan ---------------------
@penjualan_bp.route('/penjualan', methods=['POST'])
def add_penjualan():
    conn = None
    cursor = None
    try:
        data = request.get_json()
        tanggal = data.get('tanggal')
        kode_barang = data.get('kodeBarang')
        nama_barang = data.get('namaBarang')
        jumlah = data.get('jumlah')
        total = int(str(data.get('total')).replace('Rp', '').replace('.', ''))

        if not all([tanggal, kode_barang, nama_barang, jumlah, total]):
            return jsonify({'message': 'Semua field wajib diisi'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO penjualan (tanggal, kode_barang, nama_barang, jumlah, total) VALUES (%s,%s,%s,%s,%s)",
            (tanggal, kode_barang, nama_barang, jumlah, total)
        )
        conn.commit()
        return jsonify({'message': 'Data penjualan berhasil ditambahkan'}), 201
    except Exception as e:
        print(f"Error add penjualan: {e}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Update Penjualan ---------------------
@penjualan_bp.route('/penjualan/<string:id>', methods=['PUT'])
def update_penjualan(id):
    conn = None
    cursor = None
    try:
        data = request.get_json()
        tanggal = data.get('tanggal')
        kode_barang = data.get('kodeBarang')
        nama_barang = data.get('namaBarang')
        jumlah = data.get('jumlah')
        total = int(str(data.get('total')).replace('Rp', '').replace('.', ''))

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE penjualan SET tanggal=%s, kode_barang=%s, nama_barang=%s, jumlah=%s, total=%s WHERE id=%s",
            (tanggal, kode_barang, nama_barang, jumlah, total, id)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({'message': 'Data penjualan tidak ditemukan'}), 404
        return jsonify({'message': 'Data penjualan berhasil diupdate'}), 200
    except Exception as e:
        print(f"Error update penjualan: {e}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Hapus Penjualan ----------------------
@penjualan_bp.route('/penjualan/<string:id>', methods=['DELETE'])
def delete_penjualan(id):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM penjualan WHERE id=%s", (id,))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({'message': 'Data penjualan tidak ditemukan'}), 404
        return jsonify({'message': 'Data penjualan berhasil dihapus'}), 200
    except mysql.connector.Error as err:
        print(f"Error delete penjualan: {err}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Upload Excel/CSV ---------------------
@penjualan_bp.route('/upload-penjualan', methods=['POST'])
def upload_penjualan():
    if 'file' not in request.files:
        return jsonify({'message': 'Tidak ada file yang diunggah'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'Nama file kosong'}), 400

    try:
        if file.filename.endswith('.xlsx'):
            df = pd.read_excel(file)
        elif file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            return jsonify({'message': 'Format file tidak didukung'}), 400
    except Exception as e:
        return jsonify({'message': f'Gagal membaca file: {str(e)}'}), 500

    df.columns = df.columns.str.lower().str.strip()

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        imported_count = 0

        kode_col = find_valid_column(df.columns, ['kode barang', 'kode'])
        nama_col = find_valid_column(df.columns, ['nama barang', 'nama'])
        jumlah_col = find_valid_column(df.columns, ['jumlah terjual', 'jumlah'])
        tanggal_col = find_valid_column(df.columns, ['tanggal'])

        if not all([kode_col, nama_col, jumlah_col, tanggal_col]):
            return jsonify({'message': 'Kolom file tidak lengkap'}), 400

        for _, row in df.iterrows():
            tanggal = row.get(tanggal_col)
            kode_barang = str(row.get(kode_col, '')).strip()
            nama_barang = str(row.get(nama_col, '')).strip()
            jumlah = row.get(jumlah_col)
            if not kode_barang or pd.isna(jumlah):
                continue

            # cari harga
            barang_cursor = conn.cursor()
            barang_cursor.execute("SELECT harga FROM barang WHERE kode=%s", (kode_barang,))
            harga_row = barang_cursor.fetchone()
            barang_cursor.close()
            if not harga_row:
                continue
            total = int(harga_row[0]) * int(jumlah)

            cursor.execute(
                "INSERT INTO penjualan (tanggal, kode_barang, nama_barang, jumlah, total) VALUES (%s,%s,%s,%s,%s)",
                (tanggal, kode_barang, nama_barang, jumlah, total)
            )
            conn.commit()
            imported_count += 1

        return jsonify({'message': f'{imported_count} data berhasil diimpor.'}), 200
    except Exception as e:
        print(f"Error impor penjualan: {e}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
