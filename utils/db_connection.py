import os
from pathlib import Path
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, text
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Always resolve DB path relative to THIS file's location
# utils/db_connection.py → parent = utils/ → parent = project root
BASE_DIR = Path(__file__).resolve().parent.parent #This acts like a GPS. It finds exactly my project is on my hard drive so the Notebook and the App don't get lost
DB_PATH  = BASE_DIR / "cricket_stats.db"

# Use .env value if set, otherwise use absolute path
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

print(f"[DB] Using: {DATABASE_URL}")  # remove this after confirming it works

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

Base = declarative_base()


class Match(Base):
    __tablename__ = "matches"

    match_id     = Column(Integer, primary_key=True, index=True)
    series_name  = Column(String)
    match_desc   = Column(String)
    match_format = Column(String)
    start_date   = Column(String)
    status       = Column(String)
    team1_name   = Column(String)
    team2_name   = Column(String)


class Player(Base):
    __tablename__ = "players"

    player_id    = Column(Integer, primary_key=True, index=True)
    name         = Column(String)
    team_name    = Column(String)
    playing_role = Column(String)


class PlayerMatchStat(Base):
    __tablename__ = "player_match_stats"

    stat_id       = Column(Integer, primary_key=True, autoincrement=True)
    match_id      = Column(Integer, ForeignKey("matches.match_id"))
    player_id     = Column(Integer, ForeignKey("players.player_id"))
    runs_scored   = Column(Integer, default=0)
    balls_faced   = Column(Integer, default=0)
    fours         = Column(Integer, default=0)
    sixes         = Column(Integer, default=0)
    wickets_taken = Column(Integer, default=0)
    overs_bowled  = Column(Float,   default=0.0)
    runs_conceded = Column(Integer, default=0)


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def run_migrations():
    with engine.connect() as conn:
        result   = conn.execute(text("PRAGMA table_info(player_match_stats)"))
        existing = [row[1] for row in result.fetchall()]

        migrations = {
            "overs_bowled":  "ALTER TABLE player_match_stats ADD COLUMN overs_bowled FLOAT DEFAULT 0.0",
            "runs_conceded": "ALTER TABLE player_match_stats ADD COLUMN runs_conceded INTEGER DEFAULT 0",
        }

        for col, sql in migrations.items():
            if col not in existing:
                conn.execute(text(sql))
                print(f"✅ Migration applied: {col}")

        conn.commit()


def init_db():
    Base.metadata.create_all(bind=engine)
    run_migrations()
    print("✅ Database ready.")


if __name__ == "__main__":
    init_db()

#this file is our Data Foundation. It defines our Database Schema using Python classes, 
#standardizes our File Paths so all tools stay synced, 
#and provides a Migration Engine that allows our database to evolve safely as we add more complex cricket metrics



#implemented a Migration Engine to handle Schema Evolution. 
# The primary problem we faced was a mismatch between our expanding data requirements and our existing database structure. 
# Without migrations, adding new metrics like 'Overs Bowled' would have required a full database reset, 
# leading to Data Loss. By using a migration script, we can dynamically 'patch' the database structure, 
# ensuring our analytics can grow while maintaining the Integrity of the historical match data we've already ingested