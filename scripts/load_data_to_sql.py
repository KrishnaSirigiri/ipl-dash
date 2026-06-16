import pandas as pd
import sqlite3
from pathlib import Path

# Get project root directory
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data'

# Paths
DB_PATH = DATA_DIR / 'ipl_database.db'
MATCHES_PATH = DATA_DIR / 'matches_cleaned.csv'
DELIVERIES_PATH = DATA_DIR / 'deliveries_cleaned.csv'

# Load cleaned CSVs
print("Loading cleaned data...")
matches = pd.read_csv(MATCHES_PATH)
deliveries = pd.read_csv(DELIVERIES_PATH)

# Create SQLite connection
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Drop existing tables (if re-running)
cursor.execute('DROP TABLE IF EXISTS deliveries')
cursor.execute('DROP TABLE IF EXISTS matches')

print("Creating tables...")

# Create matches table
matches.to_sql('matches', conn, if_exists='replace', index=False)

# Create deliveries table
deliveries.to_sql('deliveries', conn, if_exists='replace', index=False)

# Create indexes for faster queries
print("Creating indexes...")
cursor.execute('CREATE INDEX idx_match_id ON deliveries(match_id)')
cursor.execute('CREATE INDEX idx_batter ON deliveries(batter)')
cursor.execute('CREATE INDEX idx_bowler ON deliveries(bowler)')
cursor.execute('CREATE INDEX idx_year ON matches(year)')

conn.commit()
print("✓ Database created successfully!")
print(f"Matches table: {len(matches)} rows")
print(f"Deliveries table: {len(deliveries)} rows")

# Verify
result = pd.read_sql('SELECT COUNT(*) as total FROM matches', conn)
print(f"\nVerification - Total matches in DB: {result['total'][0]}")

# Show sample data
print("\nSample data from matches table:")
sample_matches = pd.read_sql('SELECT * FROM matches LIMIT 3', conn)
print(sample_matches)

conn.close()
print("\n✓ All done! Database is ready for analysis.")
