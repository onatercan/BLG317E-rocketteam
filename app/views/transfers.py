from flask import Blueprint, render_template, request, redirect, url_for, flash
# Import the connection function from your db.py file
from app.db import get_db_connection 
from datetime import datetime


transfers_bp = Blueprint('transfers', __name__, url_prefix='/transfers')


# LISTING PAGE (SELECT Operation)
@transfers_bp.route('/')
def index():
    # Establish database connection
    conn = get_db_connection()
    if conn is None:
        return "Database connection error!", 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Query: Get the latest 10 transfers (update: only paid ones)
        query = "SELECT * FROM transfers WHERE transfer_fee > 0 ORDER BY transfer_date DESC LIMIT 10"
        cursor.execute(query)
        latest_transfers = cursor.fetchall()

        # get players for dropdown
        cursor.execute("SELECT player_id, name FROM players ORDER BY name")
        players = cursor.fetchall()

        # get clubs for dropdown
        cursor.execute("SELECT club_id, name FROM clubs ORDER BY name")
        clubs = cursor.fetchall()

        # Debug Log
        print(f"--- Fetched Record Count: {len(latest_transfers)} ---")

        return render_template('transfers.html', transfers=latest_transfers, players=players, clubs=clubs)
        
    except Exception as e:
        print(f"SQL Error: {e}")
        return f"Error: {e}"
        
    finally:
        # Always close the cursor and connection
        if conn and cursor:
            cursor.close()
            conn.close()

# ADD TRANSFER (INSERT operation)
@transfers_bp.route('/add', methods=['POST'])
def add_transfer():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Get data from the form
    # ids form dropdowns
    player_id = request.form.get('player_id')
    player_id = player_id if player_id else None

    from_club_id = request.form.get('from_club_id')
    from_club_id = from_club_id if from_club_id else None

    to_club_id = request.form.get('to_club_id')
    to_club_id = to_club_id if to_club_id else None

    # names from manuel inputs 
    player_manual = request.form.get('player_manual')
    from_club_manual = request.form.get('from_club_manual')
    to_club_manual = request.form.get('to_club_manual')

    date = request.form.get('transfer_date')
    season = request.form.get('transfer_season')
    fee = request.form.get('transfer_fee')
    market_value = request.form.get('market_value')

    # player: first check dropdown, then manual
    final_player_name = None
    final_player_id = None

    if player_id: #select from list
        final_player_id = player_id
        cursor.execute("SELECT name FROM players WHERE player_id = %s", (player_id,))
        res = cursor.fetchone()
        final_player_name = res['name'] if res else None

    elif player_manual: #manual 
        final_player_name = player_manual
        final_player_id = None # I should think about this because player_id is foreign key

    # from club
    final_from_name = None
    final_from_id = None

    if from_club_id: #select from list
        final_from_id = from_club_id
        cursor.execute("SELECT name FROM clubs WHERE club_id = %s", (from_club_id,))
        res = cursor.fetchone()
        final_from_name = res['name'] if res else None
    elif from_club_manual: # manual
        final_from_name = from_club_manual
        final_from_id = None

    #to club
    final_to_name = None
    final_to_id = None

    if to_club_id:
        final_to_id = to_club_id
        cursor.execute("SELECT name FROM clubs WHERE club_id = %s", (to_club_id,))
        res = cursor.fetchone()
        final_to_name = res['name'] if res else None
    elif to_club_manual:
        final_to_name = to_club_manual
        final_to_id = None


    # Check mandatory fields: player, from club, to club, Date, Fee
        missing_fields = []
        if not final_player_name: missing_fields.append("Player")
        if not final_from_name: missing_fields.append("From Club")
        if not final_to_name: missing_fields.append("To Club")
        if not date: missing_fields.append("Date")
        if not fee: missing_fields.append("Fee")

        if missing_fields:
            flash(f"Error: These fields are mandatory: {', '.join(missing_fields)}", 'danger')
            return redirect(url_for('transfers.index'))
    
    # fee check
    if float(fee) <= 0:
        flash('Transfer fee must be greater thn 0', 'danger')
        return redirect(url_for('transfers.index'))
    
    # date check 
    try:
        # Try to parse the string into a date object
        valid_date = datetime.strptime(date, '%Y-%m-%d')
    except ValueError:
        flash('Invalid Date Format! Please use YYYY-MM-DD (e.g., 2025-12-19).', 'danger')
        return redirect(url_for('transfers.index'))

    try:
        # Query: Insert
        insert_query = """
            INSERT INTO transfers (
                player_id, from_club_id, to_club_id, transfer_date, transfer_season, 
                transfer_fee, market_value_in_eur, 
                player_name, from_club_name, to_club_name
            ) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values= (player_id, from_club_id, to_club_id, date, season, fee, market_value,
                 final_player_name, final_from_name, final_to_name)

        cursor.execute(insert_query, values)
        conn.commit()
        flash('Transfer added successfully!', 'success')

    except Exception as e:
        conn.rollback()
        flash(f'Database Error: {e}', 'danger')
        print(f"INSERT ERROR: {e}")

    finally: 
        cursor.close()
        conn.close()

    return redirect(url_for('transfers.index'))