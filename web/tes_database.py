
from database import get_db_connection

connection = get_db_connection()

if connection:
    print("BERHASIL: KopiLens terhubung ke MySQL!")

    cursor = connection.cursor()
    cursor.execute("SHOW TABLES")

    print("Daftar tabel:")
    for table in cursor.fetchall():
        print(table[0])

    cursor.close()
    connection.close()
else:
    print("GAGAL: Periksa konfigurasi database.")
