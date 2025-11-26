CREATE DATABASE IF NOT EXISTS TRANSFERMARKT;
USE TRANSFERMARKT;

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
    
    CONSTRAINT games_home_club FOREIGN KEY (home_club_id) 
    REFERENCES Clubs(club_id)
    ON DELETE CASCADE 
    ON UPDATE CASCADE,
    
    CONSTRAINT games_away_club FOREIGN KEY (away_club_id) 
    REFERENCES Clubs(club_id)
    ON DELETE CASCADE 
    ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;