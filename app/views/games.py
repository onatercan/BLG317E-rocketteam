from flask import Blueprint, render_template, jsonify, request
from app.db import get_db_connection
from mysql.connector import Error

games_bp = Blueprint('games', __name__)

@games_bp.route("/games")
def manage_games_page():
    return render_template("games.html")

@games_bp.route("/api/clubs", methods=["GET"])
def get_clubs():
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT club_id, name FROM Clubs ORDER BY name") 
        clubs = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(clubs)
    except Error as e:
        print(f"Error fetching clubs: {e}")
        return jsonify({"error": "Failed to retrieve clubs"}), 500

@games_bp.route("/api/competitions", methods=["GET"])
def get_competitions():
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT competition_id, competition_name FROM Competitions ORDER BY competition_name")
        competitions = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(competitions)
    except Error as e:
        print(f"Error fetching competitions: {e}")
        return jsonify({"error": "Failed to retrieve competitions"}), 500

@games_bp.route("/api/games", methods=["GET"])
def get_games():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 10
    offset = (page - 1) * per_page
    
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
        cursor = conn.cursor(dictionary=True)

        # Total count for pagination
        cursor.execute("SELECT COUNT(*) AS total FROM Games")
        total_count_row = cursor.fetchone() or {"total": 0}
        total_count = total_count_row["total"]

        query = """
            SELECT 
                g.game_id, g.date, hc.name AS home_club, ac.name AS away_club, 
                g.home_club_goals, g.away_club_goals, g.season
            FROM Games g
            JOIN Clubs hc ON g.home_club_id = hc.club_id
            JOIN Clubs ac ON g.away_club_id = ac.club_id
            ORDER BY g.date DESC
            LIMIT %s OFFSET %s
        """
        cursor.execute(query, (per_page, offset))
        games = cursor.fetchall()
        cursor.close()
        conn.close()
        total_pages = (total_count + per_page - 1) // per_page if per_page else 1
        return jsonify({
            "games": games,
            "current_page": page,
            "total_pages": total_pages,
            "total_count": total_count
        })
    except Error as e:
        print(f"Error fetching games: {e}")
        return jsonify({"error": "Failed to retrieve games"}), 500

@games_bp.route("/api/games/<int:game_id>", methods=["GET"])
def get_game_details(game_id):
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Games WHERE game_id = %s", (game_id,))
        game = cursor.fetchone()
        cursor.close()
        conn.close()
        if game:
            return jsonify(game)
        return jsonify({"error": "Game not found"}), 404
    except Error as e:
        print(f"Error fetching game details: {e}")
        return jsonify({"error": "Failed to retrieve game details"}), 500

@games_bp.route("/api/games/add", methods=["POST"])
def add_game():
    data = request.get_json()
    required_fields = ['home_club_id', 'away_club_id', 'season', 'date', 'home_club_goals', 'away_club_goals', 'competition_id']
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400

    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
        cursor = conn.cursor()
        query = """
            INSERT INTO Games (home_club_id, away_club_id, season, date, home_club_goals, away_club_goals, stadium, attendance, competition_id) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data['home_club_id'], data['away_club_id'], data['season'], data['date'], 
            data['home_club_goals'], data['away_club_goals'], data.get('stadium'), data.get('attendance'), data['competition_id']
        ))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True, "message": "Game added successfully"})
    except Error as e:
        print(f"Error adding game: {e}")
        return jsonify({"error": str(e)}), 500

@games_bp.route("/api/games/update/<int:game_id>", methods=["PUT"])
def update_game(game_id):
    data = request.get_json()
    
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = conn.cursor()
        query = """
            UPDATE Games SET date=%s, season=%s, home_club_goals=%s, away_club_goals=%s, 
                         stadium=%s, attendance=%s, competition_id=%s
            WHERE game_id=%s
        """
        cursor.execute(query, (
            data['date'], data['season'], data['home_club_goals'], data['away_club_goals'],
            data.get('stadium'), data.get('attendance'), data.get('competition_id'), game_id
        ))
        conn.commit()
        
        updated_rows = cursor.rowcount
        cursor.close()
        conn.close()

        if updated_rows == 0:
            return jsonify({"error": "Game not found or no data changed"}), 404
        
        return jsonify({"success": True, "message": "Game updated successfully"})
    except Error as e:
        print(f"Error updating game: {e}")
        return jsonify({"error": str(e)}), 500

@games_bp.route("/api/games/delete/<int:game_id>", methods=["DELETE"])
def delete_game(game_id):
    try:
        conn = get_db_connection()
        if conn is None:
            return jsonify({"error": "Database connection failed"}), 500
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Games WHERE game_id = %s", (game_id,))
        conn.commit()
        
        deleted_rows = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted_rows == 0:
            return jsonify({"error": "Game not found"}), 404
            
        return jsonify({"success": True, "message": "Game deleted successfully"})
    except Error as e:
        print(f"Error deleting game: {e}")
        return jsonify({"error": str(e)}), 500
