from flask import Blueprint, render_template, jsonify, request
from app.db import get_db_connection
from mysql.connector import Error

games_bp = Blueprint('games', __name__)

@games_bp.route("/manage_games")
def manage_games_page():
    return render_template("games.html")

@games_bp.route("/api/clubs", methods=["GET"])
def get_clubs():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT club_id, name FROM Clubs ORDER BY name")
        clubs = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(clubs)
    except Error as e:
        print(f"Error fetching clubs: {e}")
        return jsonify({"error": "Failed to retrieve clubs"}), 500

@games_bp.route("/api/games", methods=["GET"])
def get_games():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        # Joining with Clubs table to get home and away club names
        query = """
            SELECT 
                g.game_id, 
                g.date, 
                hc.name AS home_club, 
                ac.name AS away_club, 
                g.home_club_goals, 
                g.away_club_goals,
                g.season,
                g.stadium,
                g.attendance,
                g.competition_id
            FROM Games g
            JOIN Clubs hc ON g.home_club_id = hc.club_id
            JOIN Clubs ac ON g.away_club_id = ac.club_id
        """
        cursor.execute(query)
        games = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(games)
    except Error as e:
        print(f"Error fetching games: {e}")
        return jsonify({"error": "Failed to retrieve games"}), 500

@games_bp.route("/api/games/add", methods=["POST"])
def add_game():
    data = request.get_json()
    # Assuming the form sends all these fields
    game_id = data.get('game_id')
    home_club_id = data.get('home_club_id')
    away_club_id = data.get('away_club_id')
    season = data.get('season')
    game_date = data.get('date')
    home_club_goals = data.get('home_club_goals')
    away_club_goals = data.get('away_club_goals')
    stadium = data.get('stadium')
    attendance = data.get('attendance')
    competition_id = data.get('competition_id')

    # Basic validation
    if not all([game_id, home_club_id, away_club_id, season, game_date, competition_id]):
        return jsonify({"error": "Missing required fields"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO Games (game_id, home_club_id, away_club_id, season, date, home_club_goals, away_club_goals, stadium, attendance, competition_id) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (game_id, home_club_id, away_club_id, season, game_date, home_club_goals, away_club_goals, stadium, attendance, competition_id))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True, "message": "Game added successfully"})
    except Error as e:
        print(f"Error adding game: {e}")
        return jsonify({"error": str(e)}), 500