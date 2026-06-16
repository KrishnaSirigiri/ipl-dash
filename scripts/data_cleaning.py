import pandas as pd
import re
from pathlib import Path

# Get project root directory
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data'

# Load datasets
matches = pd.read_csv(DATA_DIR / 'matches.csv')
deliveries = pd.read_csv(DATA_DIR / 'deliveries.csv')

# Standard team name mapping
TEAM_MAPPING = {
    'Chennai Super Kings': 'CSK',
    'Mumbai Indians': 'MI',
    'Royal Challengers Bangalore': 'RCB',
    'Kolkata Knight Riders': 'KKR',
    'Delhi Capitals': 'DC',
    'Rajasthan Royals': 'RR',
    'Punjab Kings': 'PBKS',
    'Sunrisers Hyderabad': 'SRH',
    'Gujarat Titans': 'GT',
    'Lucknow Super Giants': 'LSG',
    'Chennai Super Kings ': 'CSK',  # Extra space variants
    'Mumbai Indians ': 'MI',
}

def standardize_team_names(df, team_col):
    """Standardize team names in dataframe"""
    df[team_col] = df[team_col].str.strip()  # Remove leading/trailing spaces
    df[team_col] = df[team_col].replace(TEAM_MAPPING)
    return df

# Apply cleaning to matches
matches = standardize_team_names(matches, 'team1')
matches = standardize_team_names(matches, 'team2')
matches = standardize_team_names(matches, 'winner')

# Apply cleaning to deliveries
deliveries = standardize_team_names(deliveries, 'batting_team')
deliveries = standardize_team_names(deliveries, 'bowling_team')

# Standardize player names (remove extra spaces)
player_cols = ['batter', 'non_striker', 'bowler', 'player_dismissed', 'dismissal_player']
for col in player_cols:
    if col in deliveries.columns:
        deliveries[col] = deliveries[col].str.strip()

# Convert date columns to datetime
if 'date' in matches.columns:
    matches['date'] = pd.to_datetime(matches['date'])
    matches['year'] = matches['date'].dt.year

# Handle missing values
print("Missing values in matches:")
print(matches.isnull().sum())

print("\nMissing values in deliveries:")
print(deliveries.isnull().sum())

# Save cleaned data
matches.to_csv(DATA_DIR / 'matches_cleaned.csv', index=False)
deliveries.to_csv(DATA_DIR / 'deliveries_cleaned.csv', index=False)

print("\n✓ Data cleaning complete!")
print(f"Matches shape: {matches.shape}")
print(f"Deliveries shape: {deliveries.shape}")
