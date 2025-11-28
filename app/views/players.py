from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.db import get_db_connection
from mysql.connector import Error

# Blueprint Definition
players_bp = Blueprint('players', __name__, url_prefix='/players')


# LISTING PAGE
@players_bp.route('/')
def index():
    return render_template('players.html')


# API: Get all players
@players_bp.route('/api/players', methods=['GET'])
def get_players():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = """
            SELECT 
                p.player_id,
                p.name,
                p.current_club_id,
                c.name AS club_name,
                p.last_season,
                p.country_of_citizenship,
                p.date_of_birth,
                p.position,
                p.sub_position,
                p.foot,
                p.market_value,
                p.image_url
            FROM Players p
            LEFT JOIN Clubs c ON p.current_club_id = c.club_id
            ORDER BY p.name
            LIMIT 50
        """
        cursor.execute(query)
        players = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(players)
    except Error as e:
        print(f"Error fetching players: {e}")
        return jsonify({"error": "Failed to retrieve players"}), 500


# API: Get clubs for dropdown
@players_bp.route('/api/clubs', methods=['GET'])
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


# API: Add new player
@players_bp.route('/api/players/add', methods=['POST'])
def add_player():
    data = request.get_json()
    
    name = data.get('name')
    current_club_id = data.get('current_club_id') if data.get('current_club_id') else None
    last_season = data.get('last_season') if data.get('last_season') else None
    country_of_citizenship = data.get('country_of_citizenship')
    date_of_birth = data.get('date_of_birth') if data.get('date_of_birth') else None
    position = data.get('position')
    sub_position = data.get('sub_position')
    foot = data.get('foot')
    market_value = data.get('market_value') if data.get('market_value') else None
    image_url = data.get('image_url')

    # Basic validation
    if not name:
        return jsonify({"error": "Player name is required"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO Players (
                name, current_club_id, last_season, country_of_citizenship,
                date_of_birth, position, sub_position, foot, market_value, image_url
            ) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            name,
            current_club_id if current_club_id else None,
            int(last_season) if last_season else None,
            country_of_citizenship if country_of_citizenship else None,
            date_of_birth if date_of_birth else None,
            position if position else None,
            sub_position if sub_position else None,
            foot if foot else None,
            float(market_value) if market_value else None,
            image_url if image_url else None
        )
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True, "message": "Player added successfully"})
    except Error as e:
        print(f"Error adding player: {e}")
        return jsonify({"error": str(e)}), 500