# logic/crud.py
from logic.connection import get_connection

# INSERT
def insert_data(no_pesanan, pesanan, jumlah, omzet, catatan, bulan):
    conn = get_connection()
    if conn is None:
        raise ConnectionError("Tidak dapat terhubung ke database")

    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO pesanan (no_pesanan, pesanan, jumlah, omzet, catatan, bulan)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (no_pesanan, pesanan, jumlah, omzet, catatan, bulan))
        conn.commit()
    except Exception as e:
        print("Insert error:", e)
        raise e
    finally:
        conn.close()

# UPDATE DATA
def update_data(id, no_pesanan, pesanan, jumlah, omzet, catatan, bulan):
    conn = get_connection()           # <<< WAJIB ADA
    cursor = conn.cursor()

    sql = """
        UPDATE pesanan SET
            no_pesanan=%s,
            pesanan=%s,
            jumlah=%s,
            omzet=%s,
            catatan=%s,
            bulan=%s
        WHERE id=%s
    """
    cursor.execute(sql, (no_pesanan, pesanan, jumlah, omzet, catatan, bulan, id))
    conn.commit()
    conn.close()    

# DELETE DATA
def delete_data(id_val):
    conn = get_connection()
    if conn is None:
        raise ConnectionError("Tidak dapat terhubung ke database")

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM pesanan WHERE id=%s", (id_val,))
        conn.commit()
    except Exception as e:
        print("Delete error:", e)
        raise e
    finally:
        conn.close()
