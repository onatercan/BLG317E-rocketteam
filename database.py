import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# .env dosyasını yükle
load_dotenv()


def get_connection():
    """MySQL bağlantısını kurar, hata olursa None döner."""
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
        )
        return connection
    except Error as e:
        print(f"[DB] Connection error: {e}")
        return None


def get_all_clubs(limit=20):
    """Clubs tablosundan birkaç satır döndürür."""
    connection = get_connection()
    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)  # cursor
        query = """
            SELECT club_id, club_code, name, squad_size, average_age,
                   stadium_name, stadium_seats, url, net_transfer_record
            FROM Clubs
            LIMIT %s;
        """
        cursor.execute(query, (limit,))
        rows = cursor.fetchall()
        return rows
    except Error as e:
        print(f"[DB] Query error in get_all_clubs: {e}")
        return []
    finally:
        if cursor is not None:
            cursor.close()
        if connection.is_connected():
            connection.close()


def get_club_by_id(club_id):
    """Tek bir kulübü ID ile döndürür."""
    connection = get_connection()
    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT club_id, club_code, name, squad_size, average_age,
                   stadium_name, stadium_seats, url, net_transfer_record
            FROM Clubs
            WHERE club_id = %s;
        """
        cursor.execute(query, (club_id,))
        row = cursor.fetchone()
        return row
    except Error as e:
        print(f"[DB] Query error in get_club_by_id: {e}")
        return None
    finally:
        if cursor is not None:
            cursor.close()
        if connection.is_connected():
            connection.close()
