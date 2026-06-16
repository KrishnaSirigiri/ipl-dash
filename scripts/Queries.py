import pandas as pd
from sqlalchemy import create_engine
import os

# Database connection
db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'ipl_database.db')
ENGINE = create_engine(f'sqlite:///{os.path.abspath(db_path)}')

def get_top_batsmen(limit=10, min_innings=20):
    """Get top run-scorers with minimum innings filter"""
    query = f"""
    SELECT 
        batter as batsman,
        COUNT(*) as innings,
        SUM(runs) as total_runs,
        ROUND(AVG(runs), 2) as avg_runs,
        ROUND(
            SUM(CAST(runs AS FLOAT)) * 100.0 / COUNT(*), 
            2
        ) as strike_rate,
        MAX(runs) as max_score
    FROM deliveries
    GROUP BY batter
    HAVING COUNT(*) >= {min_innings}
    ORDER BY total_runs DESC
    LIMIT {limit}
    """
    return pd.read_sql(query, ENGINE)

def get_top_bowlers(limit=10, min_balls=100):
    """Get top bowlers by wickets"""
    query = f"""
    SELECT 
        bowler,
        COUNT(*) as balls_bowled,
        SUM(CASE WHEN is_wicket = 1 THEN 1 ELSE 0 END) as wickets,
        ROUND(
            SUM(CASE WHEN is_wicket = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
            2
        ) as wicket_rate,
        ROUND(
            SUM(runs + extras) / CAST(
                SUM(CASE WHEN is_wicket = 1 THEN 1 ELSE 0 END) AS FLOAT
            ), 2
        ) as avg_runs_per_wicket
    FROM deliveries
    GROUP BY bowler
    HAVING COUNT(*) >= {min_balls}
    ORDER BY wickets DESC
    LIMIT {limit}
    """
    return pd.read_sql(query, ENGINE)

def get_head_to_head(team1, team2):
    """Head-to-head stats between two teams"""
    query = f"""
    SELECT 
        team1,
        team2,
        COUNT(*) as total_matches,
        SUM(CASE WHEN winner = team1 THEN 1 ELSE 0 END) as team1_wins,
        SUM(CASE WHEN winner = team2 THEN 1 ELSE 0 END) as team2_wins,
        ROUND(
            SUM(CASE WHEN winner = team1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
            2
        ) as team1_win_pct
    FROM matches
    WHERE (team1 = '{team1}' AND team2 = '{team2}')
       OR (team1 = '{team2}' AND team2 = '{team1}')
    """
    return pd.read_sql(query, ENGINE)

def get_venue_stats():
    """Average scores by venue"""
    query = """
    SELECT 
        venue,
        COUNT(DISTINCT id) as matches,
        ROUND(AVG(result_margin), 2) as avg_margin,
        COUNT(DISTINCT year) as seasons
    FROM matches
    GROUP BY venue
    ORDER BY matches DESC
    """
    return pd.read_sql(query, ENGINE)

def get_player_career(player_name):
    """Season-by-season stats for a player"""
    query = f"""
    SELECT 
        m.year,
        COUNT(DISTINCT d.match_id) as innings,
        SUM(d.runs) as runs,
        ROUND(AVG(d.runs), 2) as avg_runs,
        ROUND(
            SUM(CAST(d.runs AS FLOAT)) * 100.0 / COUNT(*),
            2
        ) as strike_rate
    FROM deliveries d
    JOIN matches m ON d.match_id = m.id
    WHERE d.batter = '{player_name}'
    GROUP BY m.year
    ORDER BY m.year ASC
    """
    return pd.read_sql(query, ENGINE)

def get_team_performance(team):
    """Season-wise performance for a team"""
    query = f"""
    SELECT 
        year,
        COUNT(*) as total_matches,
        SUM(CASE WHEN winner = '{team}' THEN 1 ELSE 0 END) as wins,
        ROUND(
            SUM(CASE WHEN winner = '{team}' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
            2
        ) as win_pct
    FROM matches
    WHERE team1 = '{team}' OR team2 = '{team}'
    GROUP BY year
    ORDER BY year ASC
    """
    return pd.read_sql(query, ENGINE)

# Test queries
if __name__ == "__main__":
    print("Top Batsmen:")
    print(get_top_batsmen(limit=10, min_innings=1))
    
    print("\nTop Bowlers:")
    print(get_top_bowlers(limit=10, min_balls=1))
    
    print("\nVenue Stats:")
    print(get_venue_stats())
