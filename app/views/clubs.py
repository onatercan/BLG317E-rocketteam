from flask import Blueprint, render_template, jsonify, request
from app.db import get_db_connection
from mysql.connector import Error

# Blueprint ismini 'clubs' olarak tanımlıyoruz
clubs_bp = Blueprint('clubs', __name__)


# 1. HTML Sayfasını Gösteren Route
@clubs_bp.route("/manage_clubs")
def manage_clubs_page():
    # templates klasöründe clubs.html olduğunu varsayıyoruz
    return render_template("clubs.html")


# 2. Tüm Kulüpleri Listeleyen API (GET)
@clubs_bp.route("/api/clubs_list", methods=["GET"])
def get_all_clubs():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Senin tablonun tüm sütunlarını çeken sorgu
        query = """
            SELECT 
                club_id, 
                club_code, 
                name, 
                squad_size, 
                average_age, 
                stadium_name, 
                stadium_seats, 
                url 
            FROM Clubs 
            ORDER BY name
        """
        cursor.execute(query)
        clubs = cursor.fetchall()

        cursor.close()
        conn.close()
        return jsonify(clubs)
    except Error as e:
        print(f"Error fetching clubs: {e}")
        return jsonify({"error": "Failed to retrieve clubs"}), 500


# 3. Yeni Kulüp Ekleyen API (POST)
@clubs_bp.route("/api/clubs/add", methods=["POST"])
def add_club():
    data = request.get_json()

    # Formdan veya JSON'dan gelen verileri alıyoruz
    club_id = data.get('club_id')
    club_code = data.get('club_code')
    name = data.get('name')
    squad_size = data.get('squad_size', 0)  # Eğer boş gelirse default 0
    average_age = data.get('average_age')
    stadium_name = data.get('stadium_name')
    stadium_seats = data.get('stadium_seats')
    url = data.get('url')

    # Basit validasyon: Primary Key ve Not Null alanlar
    # SQL şemana göre 'name' NOT NULL, 'club_id' PRIMARY KEY
    if not all([club_id, name]):
        return jsonify({"error": "Missing required fields (club_id, name)"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO Clubs (club_id, club_code, name, squad_size, average_age, stadium_name, stadium_seats, url) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(query, (club_id, club_code, name, squad_size, average_age, stadium_name, stadium_seats, url))

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True, "message": "Club added successfully"})
    except Error as e:
        print(f"Error adding club: {e}")
        # Hata mesajını (örn: Duplicate entry for Primary Key) geri döndürür
        return jsonify({"error": str(e)}), 500
