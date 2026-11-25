
import mysql.connector
from mysql.connector import Error


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="kopilens_db",
            port=3306
        )

        if connection.is_connected():
            return connection

    except Error as error:
        print(f"Koneksi database gagal: {error}")

    return None
