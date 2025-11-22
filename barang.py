from flask import Blueprint, request, jsonify
import pandas as pd
import mysql.connector
from db_config import get_db_connection   # atau from database import get_db_connection

barang_bp = Blueprint('barang_bp', __name__)

# --------------------- GET Semua Barang ---------------------
@barang_bp.route('/barang', methods=['GET'])
def get_all_barang():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM barang")
        return jsonify(cursor.fetchall()), 200
    except mysql.connector.Error as err:
        print(f"Error saat mengambil data barang: {err}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Tambah Barang ------------------------
@barang_bp.route('/barang', methods=['POST'])
def add_barang():
    conn = None
    cursor = None
    try:
        data = request.get_json()
        kode = data.get('kode')
        nama = data.get('nama')
        kategori = data.get('kategori')
        harga = data.get('harga')

        if not all([kode, nama, kategori, harga]):
            return jsonify({'message': 'Semua field wajib diisi'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO barang (kode, nama, kategori, harga) VALUES (%s, %s, %s, %s)",
            (kode, nama, kategori, harga)
        )
        conn.commit()
        return jsonify({'message': 'Barang berhasil ditambahkan'}), 201
    except mysql.connector.Error as err:
        print(f"Error saat menambahkan barang: {err}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Update Barang ------------------------
@barang_bp.route('/barang/<string:kode>', methods=['PUT'])
def update_barang(kode):
    conn = None
    cursor = None
    try:
        data = request.get_json()
        nama = data.get('nama')
        kategori = data.get('kategori')
        harga = data.get('harga')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE barang SET nama=%s, kategori=%s, harga=%s WHERE kode=%s",
            (nama, kategori, harga, kode)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({'message': 'Barang tidak ditemukan'}), 404
        return jsonify({'message': 'Barang berhasil diupdate'}), 200
    except mysql.connector.Error as err:
        print(f"Error saat mengupdate barang: {err}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Hapus Barang -------------------------
@barang_bp.route('/barang/<string:kode>', methods=['DELETE'])
def delete_barang(kode):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM barang WHERE kode=%s", (kode,))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({'message': 'Barang tidak ditemukan'}), 404
        return jsonify({'message': 'Barang berhasil dihapus'}), 200
    except mysql.connector.Error as err:
        print(f"Error saat menghapus barang: {err}")
        return jsonify({'message': 'Terjadi kesalahan server'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------- Upload Excel -------------------------
@barang_bp.route('/upload-barang', methods=['POST'])
def upload_barang():
    if 'file' not in request.files:
        return jsonify({'message': 'Tidak ada file yang diunggah'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'Nama file kosong'}), 400
    if not file.filename.endswith('.xlsx'):
        return jsonify({'message': 'Format file tidak didukung. Gunakan .xlsx'}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        df = pd.read_excel(file)
        df.columns = df.columns.str.lower().str.strip()

        query = "INSERT INTO barang (kode, nama, kategori, harga) VALUES (%s, %s, %s, %s)"
        data_to_insert = []
        for _, row in df.iterrows():
            kode = str(row.get('kode', '')).strip()
            nama = str(row.get('nama', '')).strip()
            kategori = str(row.get('kategori', '')).strip()
            harga = row.get('harga')
            if not kode:
                continue
            data_to_insert.append((kode, nama, kategori, harga))

        if data_to_insert:
            cursor.executemany(query, data_to_insert)
            conn.commit()
        return jsonify({'message': f'{cursor.rowcount} data berhasil diimpor.'}), 200
    except mysql.connector.Error as err:
        print(f"Error saat impor: {err}")
        return jsonify({'message': 'Terjadi kesalahan saat impor data'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
