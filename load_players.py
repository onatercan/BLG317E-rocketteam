import csv
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

def get_max_player_id(cursor):
    """Returns the highest player_id in the database"""
    cursor.execute("SELECT MAX(player_id) FROM Players")
    result = cursor.fetchone()
    return result[0] if result[0] else 0

def parse_date(date_string):
    """Parses date string (removes time information)"""
    if not date_string or not date_string.strip():
        return None
    
    date_string = date_string.strip()
    
    # If time information exists (1978-06-09 00:00:00), take only the date part
    if ' ' in date_string:
        date_string = date_string.split(' ')[0]
    
    # Check date format
    try:
        # Should be in YYYY-MM-DD format
        datetime.strptime(date_string, '%Y-%m-%d')
        return date_string
    except ValueError:
        # Additional parse attempts for different formats
        try:
            # For formats like DD/MM/YYYY
            dt = datetime.strptime(date_string, '%d/%m/%Y')
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            print(f"Warning: Could not parse date: {date_string}")
            return None

def load_players_from_csv(csv_file_path):
    """Reads Players data from CSV file and inserts into database"""
    
    try:
        # Database connection
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "TRANSFERMARKT")
        )
        cursor = conn.cursor()
        
        # Get current highest player_id
        max_id = get_max_player_id(cursor)
        print(f"Current max player_id in database: {max_id}")
        
        # Read CSV file
        with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
            csv_reader = csv.DictReader(csvfile)
            
            insert_query = """
                INSERT INTO Players (
                    player_id, name, current_club_id, last_season, country_of_citizenship,
                    date_of_birth, position, sub_position, foot, market_value, image_url
                ) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            inserted_count = 0
            error_count = 0
            skipped_count = 0
            used_ids = set()  # Track used IDs
            
            for row in csv_reader:
                try:
                    # Get player_id from CSV
                    csv_player_id = None
                    if row.get('player_id') and row['player_id'].strip():
                        try:
                            csv_player_id = int(row['player_id'])
                        except ValueError:
                            csv_player_id = None
                    
                    # If player_id doesn't exist in CSV or there's a conflict, create new ID
                    if csv_player_id is None:
                        max_id += 1
                        player_id = max_id
                    else:
                        # Use ID from CSV, but check for conflicts
                        if csv_player_id in used_ids:
                            # If conflict exists, create new ID
                            max_id += 1
                            player_id = max_id
                            print(f"Warning: Duplicate player_id {csv_player_id} found in CSV, using {player_id} instead")
                        else:
                            player_id = csv_player_id
                            # If CSV ID is greater than database max_id, update max_id
                            if player_id > max_id:
                                max_id = player_id
                    
                    used_ids.add(player_id)
                    
                    # Name is required, skip if empty
                    name = row.get('name', '').strip()
                    if not name:
                        skipped_count += 1
                        continue
                    
                    # current_club_id - None if empty
                    current_club_id = None
                    if row.get('current_club_id') and row['current_club_id'].strip():
                        try:
                            current_club_id = int(row['current_club_id'])
                        except ValueError:
                            current_club_id = None
                    
                    # last_season - None if empty
                    last_season = None
                    if row.get('last_season') and row['last_season'].strip():
                        try:
                            last_season = int(row['last_season'])
                        except ValueError:
                            last_season = None
                    
                    # country_of_citizenship
                    country_of_citizenship = row.get('country_of_citizenship', '').strip() or None
                    
                    # date_of_birth - remove time information
                    date_of_birth = parse_date(row.get('date_of_birth', ''))
                    
                    # position
                    position = row.get('position', '').strip() or None
                    
                    # sub_position
                    sub_position = row.get('sub_position', '').strip() or None
                    
                    # foot
                    foot = row.get('foot', '').strip() or None
                    
                    # market_value_in_eur -> market_value
                    market_value = None
                    if row.get('market_value_in_eur') and row['market_value_in_eur'].strip():
                        try:
                            market_value = float(row['market_value_in_eur'])
                        except ValueError:
                            market_value = None
                    
                    # image_url
                    image_url = row.get('image_url', '').strip() or None
                    
                    values = (
                        player_id,  # player_id added
                        name,
                        current_club_id,
                        last_season,
                        country_of_citizenship,
                        date_of_birth,
                        position,
                        sub_position,
                        foot,
                        market_value,
                        image_url
                    )
                    
                    cursor.execute(insert_query, values)
                    inserted_count += 1
                    
                    # Commit every 100 records (for performance)
                    if inserted_count % 100 == 0:
                        conn.commit()
                        print(f"Inserted {inserted_count} players so far...")
                    
                except mysql.connector.IntegrityError as e:
                    # Duplicate key error - skip if ID already exists or use new ID
                    if "Duplicate entry" in str(e):
                        max_id += 1
                        player_id = max_id
                        print(f"Warning: player_id conflict with database, using {player_id} instead")
                        # Retry (update player_id)
                        values = (
                            player_id,
                            name,
                            current_club_id,
                            last_season,
                            country_of_citizenship,
                            date_of_birth,
                            position,
                            sub_position,
                            foot,
                            market_value,
                            image_url
                        )
                        try:
                            cursor.execute(insert_query, values)
                            inserted_count += 1
                        except Exception as e2:
                            print(f"Error on retry: {e2}")
                            error_count += 1
                    else:
                        print(f"Integrity error: {e}")
                        error_count += 1
                except Exception as e:
                    print(f"Error inserting row: {e}")
                    print(f"Row: {row.get('name', 'Unknown')}")
                    error_count += 1
                    continue
            
            # Commit remaining records
            conn.commit()
            
            # Update AUTO_INCREMENT (for new entries)
            cursor.execute(f"ALTER TABLE Players AUTO_INCREMENT = {max_id + 1}")
            conn.commit()
            
            print(f"\n=== Import Summary ===")
            print(f"Successfully inserted: {inserted_count} players")
            print(f"Errors: {error_count}")
            print(f"Skipped (empty name): {skipped_count}")
            print(f"Next player_id will be: {max_id + 1}")
            
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"Database error: {e}")
    except FileNotFoundError:
        print(f"CSV file not found: {csv_file_path}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # CSV file path
    csv_file_path = "players.csv" 
    load_players_from_csv(csv_file_path)

