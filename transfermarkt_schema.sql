CREATE DATABASE IF NOT EXISTS TRANSFERMARKT;
USE TRANSFERMARKT;

--CREATE Clubs

--CREATE Player


CREATE TABLE Games (
    game_id INT PRIMARY KEY,
    home_club_id INT,
    away_club_id INT,
    season INT,
    date DATE,
    home_club_goals INT,
    away_club_goals INT,
    stadium VARCHAR(100),
    attendance INT,
    competition_name VARCHAR(100),
    
    CONSTRAINT fk_games_home_club FOREIGN KEY (home_club_id) 
    REFERENCES Clubs(club_id)
    ON DELETE CASCADE 
    ON UPDATE CASCADE,
    
    CONSTRAINT fk_games_away_club FOREIGN KEY (away_club_id) 
    REFERENCES Clubs(club_id)
    ON DELETE CASCADE 
    ON UPDATE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--CREATE Transfers
CREATE TABLE Transfers (
    transfer_id INT AUTO_INCREMENT PRIMARY KEY,
    player_id INT,
	transfer_date DATE,
	transfer_session VARCHAR(50) NOT NULL,
    from_club_id INT,
    to_club_id INT,
    from_club_name VARCHAR(100),  
    to_club_name VARCHAR(100),    
    transfer_fee FLOAT,
    market_value_in_eur FLOAT,
    player_name VARCHAR(100) NOT NULL,
    
    CONSTRAINT fk_transfers_player FOREIGN KEY (player_id) 
    REFERENCES Players(player_id)
    ON DELETE CASCADE 
    ON UPDATE CASCADE,
    
    CONSTRAINT fk_transfers_from_club FOREIGN KEY (from_club_id) 
    REFERENCES Clubs(club_id)
    ON DELETE SET NULL 
    ON UPDATE CASCADE,
    
    CONSTRAINT fk_transfers_to_club FOREIGN KEY (to_club_id) 
    REFERENCES Clubs(club_id)
    ON DELETE SET NULL 
    ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
-- Sets engine to InnoDB for Foreign Key support 
-- charset to utf8mb4 for special characters.


