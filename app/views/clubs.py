from flask import Blueprint, render_template, jsonify, request
from app.db import get_db_connection
from mysql.connector import Error

clubs_bp = Blueprint('clubs', __name__)


@clubs_bp.route("/manage_clubs")
def manage_clubs_page():
    return render_template("clubs.html")


@clubs_bp.route("/api/clubs_list", methods=["GET"])
def get_all_clubs():
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor(dictionary=True)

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
            ORDER BY name ASC
        """
        cursor.execute(query)
        clubs = cursor.fetchall()

        cursor.close()
        conn.close()
        return jsonify(clubs)
    except Error as e:
        print(f"Error fetching clubs: {e}")
        return jsonify({"error": "Failed to retrieve clubs"}), 500


@clubs_bp.route("/api/clubs/add", methods=["POST"])
def add_club():
    data = request.get_json()

    club_id = data.get('club_id')
    club_code = data.get('club_code')
    name = data.get('name')
    squad_size = data.get('squad_size', 0)
    average_age = data.get('average_age')
    stadium_name = data.get('stadium_name')
    stadium_seats = data.get('stadium_seats')
    url = data.get('url')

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
        return jsonify({"error": str(e)}), 500



@clubs_bp.route("/api/clubs/<int:club_id>", methods=["PUT"])
def update_club(club_id):
    data = request.get_json()
    
    name = data.get('name')
    club_code = data.get('club_code')
    squad_size = data.get('squad_size')
    average_age = data.get('average_age')
    stadium_name = data.get('stadium_name')
    stadium_seats = data.get('stadium_seats')
    url = data.get('url')

    if not name:
         return jsonify({"error": "Name field is required"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            UPDATE Clubs 
            SET name=%s, club_code=%s, squad_size=%s, average_age=%s, 
                stadium_name=%s, stadium_seats=%s, url=%s
            WHERE club_id=%s
        """
        
        cursor.execute(query, (name, club_code, squad_size, average_age, stadium_name, stadium_seats, url, club_id))
        conn.commit()

        cursor.close()
        conn.close()
        return jsonify({"success": True, "message": "Club updated successfully"})

    except Error as e:
        print(f"Error updating club: {e}")
        return jsonify({"error": str(e)}), 500



@clubs_bp.route("/api/clubs/<int:club_id>", methods=["DELETE"])
def delete_club(club_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = "DELETE FROM Clubs WHERE club_id = %s"
        cursor.execute(query, (club_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"success": True, "message": "Club deleted successfully"})

    except Error as e:
        print(f"Error deleting club: {e}")
        return jsonify({"error": str(e)}), 500
