import streamlit as st                        # Standard library for developing the interactive web interface
import pandas as pd                           # Primary data manipulation library for handling SQL result sets
from utils.db_connection import engine        # Accessing the SQLAlchemy engine for unified database connectivity

st.set_page_config(page_title="Home", layout="wide") # Initializing UI configuration and setting a wide-layout viewport

st.title("🏏 Cricbuzz Analytics Dashboard")   # Defining the primary header for the user interface
st.write("Welcome! This dashboard summarizes the data stored in your local SQLite database.")

# 1. Fetch Summary Statistics                # Section: Orchestrating high-level data aggregation
try:                                          # Implementing a robust block for database error handling
    with engine.connect() as conn:            # Establishing an active connection session with the SQL engine
        # Performing aggregate SQL queries to extract summary counts for the dashboard overview
        match_count = pd.read_sql("SELECT COUNT(*) FROM matches", conn).iloc[0,0]
        player_count = pd.read_sql("SELECT COUNT(*) FROM players", conn).iloc[0,0]
        stat_count = pd.read_sql("SELECT COUNT(*) FROM player_match_stats", conn).iloc[0,0]

    # Creating a multi-column layout for modern dashboard visualization
    col1, col2, col3 = st.columns(3)
    # Visualizing Key Performance Indicators (KPIs) via Streamlit's metric components
    col1.metric("Total Matches", match_count)
    col2.metric("Total Players", player_count)
    col3.metric("Stats Records", stat_count)

    st.divider()                              # Adding a visual separator to maintain UI hierarchy

    # 2. Show the Matches Table               # Section: Data retrieval and tabular display
    st.subheader("Stored Matches")            # Defining the secondary header for the match registry
    # Executing a SELECT * statement to pull full match records into a Pandas DataFrame
    df_matches = pd.read_sql("SELECT * FROM matches", engine)
    
    if not df_matches.empty:                  # Conditional logic to check for data existence in the SQLite file
        # Displaying the retrieved data in a sortable, interactive Streamlit dataframe
        st.dataframe(df_matches, use_container_width=True, hide_index=True)
    else:                                     # Fallback UI state for empty database scenarios
        st.info("The database is currently empty. Use the 'Live Match Tracker' to fetch and save data!")

except Exception as e:                        # Catching and reporting potential database or connection failures
    st.error(f"Error connecting to database: {e}")
    st.info("Make sure you have run 'python utils/db_connection.py' first.")