from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
#from app.db import Transfer, Player, Club # Import models

# Blueprint Definition
transfers_bp = Blueprint(name= 'transfer', import_name='main')

# TRANSFER LISTING PAGE
@transfers_bp.route('/transfers')
def index():
    # Fetch all transfers from the database
    #all_transfers = Transfer.query.all()
    return render_template('transfers.html')

# ADD NEW TRANSFER (both showing the form and saving data)
@transfers_bp.route('/add_transfers', methods=['GET', 'POST'])
def add_transfer():
    if request.method == 'POST':
        # If form is submitted
        #  Get data from the form
        player_id = request.form.get('player_id')
        from_club_id = request.form.get('from_club_id')
        to_club_id = request.form.get('to_club_id')
        date = request.form.get('transfer_date')
        season = request.form.get('transfer_season')
        fee = request.form.get('transfer_fee')
        market_value = request.form.get('market_value')

        # Fetch objects by ID to find names
        # I did this step because name columns exist in the database as well
        player_obj = Player.query.get(player_id)
        from_club_obj = Club.query.get(from_club_id)
        to_club_obj = Club.query.get(to_club_id)

        # Create new Transfer Object
        new_transfer = Transfer(
            player_id=player_id,
            from_club_id=from_club_id,
            to_club_id=to_club_id,
            transfer_date=date,
            transfer_season=season,
            transfer_fee=fee if fee else None, 
            market_value_in_eur=market_value,
            
            # Automatically fill extra columns using the objects that fetched
            player_name=player_obj.name if player_obj else None,
            from_club_name=from_club_obj.name if from_club_obj else None,
            to_club_name=to_club_obj.name if to_club_obj else None
        )

        # Add to Database and Commit
        try:
            db.session.add(new_transfer)
            db.session.commit()
            flash('Transfer added successfully!', 'success')
            return redirect(url_for('transfer.index')) # Return to list
        except Exception as e:
            db.session.rollback() # Rollback if error occurs
            flash(f'Error occurred: {e}', 'danger')

    # If page is first loaded
    
    # Need to fetch lists to populate dropdown boxes
    players = Player.query.order_by(Player.name).all()
    clubs = Club.query.order_by(Club.name).all()

    return render_template('transfers.html', players=players, clubs=clubs)