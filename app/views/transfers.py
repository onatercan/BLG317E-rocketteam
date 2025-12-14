from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.db import get_db_connection 
from datetime import datetime
import math 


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

        #PAGINATION
        page = request.args.get('page', 1, type=int)
        per_page = 20
        offset = (page-1)*per_page
        
        # Query: get transfers with player's birth year, position and citizenship details
        query= """
            SELECT 
                t.*,
                p.country_of_citizenship,
                p.position,
                YEAR(p.date_of_birth) as birth_year
            FROM transfers t
            LEFT JOIN players p ON t.player_id = p.player_id
            WHERE t.transfer_fee >0
            ORDER BY t.transfer_date DESC
            LIMIT %s OFFSET %s
        """
        cursor.execute(query, (per_page, offset))
        transfers_data = cursor.fetchall()

        #total count of pagination
        cursor.execute("SELECT COUNT(*) as total FROM transfers WHERE transfer_fee >0")
        total_count = cursor.fetchone()['total']
        total_pages = math.ceil(total_count / per_page)
        
        # get players for dropdown
        cursor.execute("SELECT player_id, name FROM players ORDER BY name")
        players = cursor.fetchall()

        # get clubs for dropdown
        cursor.execute("SELECT club_id, name FROM clubs ORDER BY name")
        clubs = cursor.fetchall()

        # Debug Log
        print(f"--- PAGE: {page}, RECORDS: {len(transfers_data)} ---")

        return render_template('transfers.html', transfers=transfers_data, players=players, clubs=clubs,
                                    current_page=page, total_pages= total_pages, total_count=total_count)
        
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

    # Get data 
    player_id_input = request.form.get('player_id')
    player_manual = request.form.get('player_manual', '').strip()
    
    player_id = player_id_input if player_id_input else None
    # for manual name typing
    player_manual_name = player_manual if player_manual else None

    from_club_id = request.form.get('from_club_id') or None
    to_club_id = request.form.get('to_club_id') or None
    
    from_club_manual = request.form.get('from_club_manual', '').strip() or None
    to_club_manual = request.form.get('to_club_manual', '').strip() or None

    date = request.form.get('transfer_date')
    season = request.form.get('transfer_season')
    fee = request.form.get('transfer_fee')

    try:
        final_player_name = None
        final_player_id = None
        final_market_value = None #otomatically called from db

        if player_id: #select from list
            final_player_id = player_id
            cursor.execute("SELECT name, market_value FROM players WHERE player_id = %s", (player_id,))
            res = cursor.fetchone()
            final_player_name = res['name'] if res else None
            if res:
                final_player_name = res['name']
                final_market_value =res['market_value']

        elif player_manual_name: #write manually
            final_player_name = player_manual_name
            cursor.execute("SELECT player_id, name, market_value FROM players WHERE name = %s",(player_manual_name,))
            existing_player = cursor.fetchone()

            if not existing_player: #if player name includes space before/after name
                query = "SELECT player_id, name, market_value FROM players WHERE name LIKE %s LIMIT 1"
                cursor.execute(query, (f"%{player_manual}%",)) 
                existing_player = cursor.fetchone()

            if existing_player:
                final_player_id = existing_player['player_id']
                final_market_value = existing_player['market_value']
        
                
            else:
                flash(f"Error: The player '{player_manual}' does not exist in db!Please add the player first.", 'danger')
                return redirect(url_for('transfers.index'))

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

        elif from_club_manual:
            cursor.execute("SELECT club_id, name FROM clubs WHERE name = %s", (from_club_manual,))
            club_match = cursor.fetchone()
            
            if not club_match:
                # Try Smart Search
                cursor.execute("SELECT club_id, name FROM clubs WHERE name LIKE %s LIMIT 1", (f"%{from_club_manual}%",))
                club_match = cursor.fetchone()
            
            if club_match:
                final_from_id = club_match['club_id']
                final_from_name = club_match['name']
            else:
                # IF NOT FOUND -> STOP AND ERROR
                flash(f"Error: The club '{from_club_manual}' does not exist in the database.", 'danger')
                return redirect(url_for('transfers.index'))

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
        
            cursor.execute("SELECT club_id, name FROM clubs WHERE name = %s", (to_club_manual,))
            club_match = cursor.fetchone()
            
            if not club_match:
                # Try Smart Search
                cursor.execute("SELECT club_id, name FROM clubs WHERE name LIKE %s LIMIT 1", (f"%{to_club_manual}%",))
                club_match = cursor.fetchone()

            if club_match:
                final_to_id = club_match['club_id']
                final_to_name = club_match['name']
            else:
                # IF NOT FOUND -> STOP AND ERROR
                flash(f"Error: The club '{to_club_manual}' does not exist in the database.", 'danger')
                return redirect(url_for('transfers.index'))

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

         # Query: Insert
        insert_query = """
            INSERT INTO transfers (
                player_id, from_club_id, to_club_id, transfer_date, transfer_season, 
                transfer_fee, market_value_in_eur, 
                player_name, from_club_name, to_club_name
            ) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values= (final_player_id, from_club_id, to_club_id, date, season, fee, final_market_value,
                 final_player_name, final_from_name, final_to_name)

        cursor.execute(insert_query, values)
        new_transfer_id = cursor.lastrowid #get last added transfer id
        if not final_player_id and new_transfer_id:
            print(f"[AUTO-FIX] Transfer {new_transfer_id} id matching is being done ...")
            fix_query = """
                UPDATE transfers t
                JOIN players p ON t.player_name = p.name
                SET t.player_id = p.player_id,
                    t.market_value_in_eur = IFNULL(p.market_value, 0)
                WHERE t.transfer_id = %s
            """
            cursor.execute(fix_query, (new_transfer_id,))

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


#  DELETE TRANSFER (DELETE Operation)

@transfers_bp.route('/delete/<int:transfer_id>', methods=['POST'])
def delete_transfer(transfer_id):
    conn = get_db_connection()
    if conn is None:
        flash('Database connection error', 'danger')
        return redirect(url_for('transfers.index'))
        
    try:
        cursor = conn.cursor()
        query = "DELETE FROM transfers WHERE transfer_id = %s"
        cursor.execute(query, (transfer_id,))
        conn.commit()
        
        flash('Transfer deleted successfully.', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting transfer: {e}', 'danger')
        print(f"DELETE ERROR: {e}")
        
    finally:
        if conn and cursor:
            cursor.close()
            conn.close()
            
    return redirect(url_for('transfers.index'))

#TRANSFER UPDATE 
@transfers_bp.route('/edit/<int:transfer_id>', methods=['GET', 'POST'])
def edit_transfer(transfer_id):
    conn = get_db_connection()
    if conn is None:
        flash('Database connection error', 'danger')
        return redirect(url_for('transfers.index'))
    
    try:
        cursor = conn.cursor(dictionary=True)
    except Exception as e:
        return f"Database Cursor Error: {e}"

    # Get Request
    if request.method == 'GET':
        cursor.execute("SELECT * FROM transfers WHERE transfer_id = %s", (transfer_id,))
        transfer = cursor.fetchone()

        if not transfer:
            flash('Transfer not found!', 'danger')
            return redirect(url_for('transfers.index'))

        player_image = None
        if transfer.get('player_id'):
            cursor.execute("SELECT image_url FROM players WHERE player_id = %s", (transfer['player_id'],))
            player_data = cursor.fetchone()
            if player_data:
                player_image = player_data['image_url']

        cursor.execute("SELECT club_id, name FROM clubs ORDER BY name")
        clubs = cursor.fetchall()

        conn.close()
        return render_template('edit_transfer.html', transfer=transfer, clubs=clubs, player_image=player_image)

    # Post Request
    elif request.method == 'POST':
        try:
            player_id = request.form.get('player_id') 

            from_club_id = request.form.get('from_club_id') or None
            to_club_id = request.form.get('to_club_id') or None
            
            from_club_manual = request.form.get('from_club_manual', '').strip() or None
            to_club_manual = request.form.get('to_club_manual', '').strip() or None

            date = request.form.get('transfer_date')
            season = request.form.get('transfer_season')
            fee = request.form.get('transfer_fee')

            
            # from club
            final_from_name = None
            final_from_id = None
            if from_club_id:
                final_from_id = from_club_id
                cursor.execute("SELECT name FROM clubs WHERE club_id = %s", (from_club_id,))
                res = cursor.fetchone()
                final_from_name = res['name'] if res else None
            
            elif from_club_manual:
                cursor.execute("SELECT club_id, name FROM clubs WHERE name = %s", (from_club_manual,))
                club_match = cursor.fetchone()
                if not club_match:
                     cursor.execute("SELECT club_id, name FROM clubs WHERE name LIKE %s LIMIT 1", (f"%{from_club_manual}%",))
                     club_match = cursor.fetchone()
                
                if club_match:
                    final_from_id = club_match['club_id']
                    final_from_name = club_match['name']
                else:
                    # IF NOT FOUND -> ERROR
                    flash(f"Error: From Club '{from_club_manual}' not found in database.", 'danger')
                    return redirect(url_for('transfers.edit_transfer', transfer_id=transfer_id))

            
            # to club
            final_to_name = None
            final_to_id = None
            if to_club_id:
                final_to_id = to_club_id
                cursor.execute("SELECT name FROM clubs WHERE club_id = %s", (to_club_id,))
                res = cursor.fetchone()
                final_to_name = res['name'] if res else None
            
            elif to_club_manual:
                cursor.execute("SELECT club_id, name FROM clubs WHERE name = %s", (to_club_manual,))
                club_match = cursor.fetchone()
                if not club_match:
                     cursor.execute("SELECT club_id, name FROM clubs WHERE name LIKE %s LIMIT 1", (f"%{to_club_manual}%",))
                     club_match = cursor.fetchone()
                
                if club_match:
                    final_to_id = club_match['club_id']
                    final_to_name = club_match['name']
                else:
                    # IF NOT FOUND -> ERROR
                    flash(f"Error: To Club '{to_club_manual}' not found in database.", 'danger')
                    return redirect(url_for('transfers.edit_transfer', transfer_id=transfer_id))


            # Update query
            update_query = """
                UPDATE transfers SET
                    from_club_id=%s, to_club_id=%s,
                    transfer_date=%s, transfer_season=%s, transfer_fee=%s,
                    from_club_name=%s, to_club_name=%s
                WHERE transfer_id=%s
            """
            values = (
                final_from_id, final_to_id,
                date, season, fee,
                final_from_name, final_to_name,
                transfer_id
            )
            
            cursor.execute(update_query, values)
            conn.commit()
            
            flash('Transfer updated successfully!', 'success')
            return redirect(url_for('transfers.index'))

        except Exception as e:
            conn.rollback()
            flash(f"Error updating transfer: {e}", "danger")
            return redirect(url_for('transfers.edit_transfer', transfer_id=transfer_id))

        finally:
            if conn and cursor:
                cursor.close()
                conn.close()