from flask import Blueprint, render_template, request, redirect, url_for, flash
# Import the connection function from your db.py file
from app.db import get_db_connection 

# Blueprint Definition
transfers_bp = Blueprint('transfers', __name__, url_prefix='/transfers')


# 1. LISTING PAGE (SELECT Operation)
@transfers_bp.route('/')
def index():
    # Establish database connection
    conn = get_db_connection()
    if conn is None:
        return "Database connection error!", 500

    try:
        # dictionary=True is crucial: It returns data as {'player_name': 'Dante'} 
        # instead of (1, 'Dante'), so your HTML {{ t.player_name }} works correctly.
        cursor = conn.cursor(dictionary=True)
        
        # SQL QUERY: Get the latest 10 transfers
        query = "SELECT * FROM transfers ORDER BY transfer_date DESC LIMIT 10"
        cursor.execute(query)
        
        latest_transfers = cursor.fetchall() # Fetch all results
        
        # Debug Log
        print(f"--- Fetched Record Count: {len(latest_transfers)} ---")

        return render_template('transfers.html', transfers=latest_transfers)
        
    except Exception as e:
        print(f"SQL Error: {e}")
        return "An error occurred while fetching data."
        
    finally:
        # Always close the cursor and connection
        if conn and cursor:
            cursor.close()
            conn.close()


# 2. ADD TRANSFER PAGE (INSERT Operation)

@transfers_bp.route('/add', methods=['GET', 'POST'])
def add_transfer():
    conn = get_db_connection()
    # If connection fails
    if conn is None:
        flash("Database connection failed.", "danger")
        return redirect(url_for('transfers.index'))

    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        # 1. Get data from the form
        player_id = request.form.get('player_id')
        from_club_id = request.form.get('from_club_id')
        to_club_id = request.form.get('to_club_id')
        date = request.form.get('transfer_date')
        season = request.form.get('transfer_season')
        fee = request.form.get('transfer_fee')
        market_value = request.form.get('market_value')

        try:
            # 2. FETCH NAMES USING SQL (Since form only sends IDs)
            
            # A. Get Player Name
            cursor.execute("SELECT name FROM players WHERE player_id = %s", (player_id,))
            p_row = cursor.fetchone()
            player_name = p_row['name'] if p_row else None

            # B. Get From Club Name
            cursor.execute("SELECT name FROM clubs WHERE club_id = %s", (from_club_id,))
            fc_row = cursor.fetchone()
            from_club_name = fc_row['name'] if fc_row else None

            # C. Get To Club Name
            cursor.execute("SELECT name FROM clubs WHERE club_id = %s", (to_club_id,))
            tc_row = cursor.fetchone()
            to_club_name = tc_row['name'] if tc_row else None

            # 3. INSERT QUERY
            insert_query = """
                INSERT INTO transfers (
                    player_id, from_club_id, to_club_id, transfer_date, transfer_season, 
                    transfer_fee, market_value_in_eur, 
                    player_name, from_club_name, to_club_name
                ) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Prepare values tuple
            values = (
                player_id, from_club_id, to_club_id, date, season, 
                fee if fee else None, market_value,
                player_name, from_club_name, to_club_name
            )

            cursor.execute(insert_query, values)
            conn.commit() # Save changes to database
            
            flash('Transfer added successfully!', 'success')
            return redirect(url_for('transfers.index'))

        except Exception as e:
            conn.rollback() # Undo changes if error occurs
            flash(f'Error occurred: {e}', 'danger')
            print(f"INSERT ERROR: {e}")
        
        finally:
            cursor.close()
            conn.close()

    # --- GET REQUEST (Show Form) ---
    # We need to fetch lists of Players and Clubs for the dropdown menus
    try:
        cursor.execute("SELECT player_id, name FROM players ORDER BY name")
        players = cursor.fetchall()

        cursor.execute("SELECT club_id, name FROM clubs ORDER BY name")
        clubs = cursor.fetchall()
        
        return render_template('transfers/add_transfer.html', players=players, clubs=clubs)
    
    except Exception as e:
        print(f"Data Fetch Error: {e}")
        return "An error occurred while loading the form."
    
    finally:
        # Close connection only if we are rendering the template (not redirecting)
        if conn and cursor:
            cursor.close()
            conn.close()