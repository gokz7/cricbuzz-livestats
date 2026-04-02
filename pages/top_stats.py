# ── IMPORTS ───────────────────────────────────────────────────────────────────
import streamlit as st                        # Web app framework for UI
import pandas as pd                           # For reading SQL results into tables
from utils.db_connection import engine        # Our database engine (not session)

# NOTE: We import 'engine' directly instead of SessionLocal because
# pd.read_sql() needs an engine object, not a session object.
# Using engine is cleaner for read-only queries.

# ══════════════════════════════════════════════════════════════════════════════
# PAGE UI STARTS HERE
# ══════════════════════════════════════════════════════════════════════════════

# Page title shown at the top of the page
st.title("📊 Player Statistics & Leaderboards")
st.markdown("Deep-dive into individual performances across all matches in the database.")

# ── SIDEBAR FILTERS ───────────────────────────────────────────────────────────
st.sidebar.header("🔧 Filters")

# Dropdown to filter by match format (Test, ODI, T20)
# We fetch distinct formats from DB so the list is always up to date
try:
    formats_df = pd.read_sql(
        "SELECT DISTINCT match_format FROM matches WHERE match_format IS NOT NULL ORDER BY match_format",
        engine
    )
    format_options = ["All Formats"] + formats_df["match_format"].tolist()
except:
    format_options = ["All Formats"]  # Fallback if DB is empty

selected_format = st.sidebar.selectbox(
    "Filter by Format",   # Label shown above the dropdown
    format_options        # The list of options to choose from
)

# Slider to choose how many players to show (top N players)
top_n = st.sidebar.slider(
    "Show Top N Players",  # Label
    min_value=5,           # Minimum value user can select
    max_value=50,          # Maximum value user can select
    value=20,              # Default value when page loads
    step=5                 # How much it jumps per step
)

# Build the WHERE clause based on format filter
# If user picks "All Formats", we don't filter. Otherwise we filter by format.
if selected_format == "All Formats":
    format_filter = ""                                          # No WHERE clause needed
else:
    format_filter = f"AND m.match_format = '{selected_format}'"  # Filter by selected format

# ── TABS: Split page into Batting and Bowling sections ────────────────────────
tab1, tab2 = st.tabs(["🏏 Batting Leaderboard", "⚾ Bowling Leaderboard"])

# ════════════════════════════════════════════════════════════════════════════
# TAB 1: BATTING LEADERBOARD
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("🏏 Top Batsmen")
    
    try:
        # SQL query to get batting stats
        # We JOIN players → player_match_stats → matches
        # to get player name, team, and aggregate batting stats
        batting_query = f"""
            SELECT 
                p.name           AS Batsman,       -- Player's full name
                p.team_name      AS Team,           -- Team they play for
                COUNT(DISTINCT s.match_id)  AS Matches,      -- Total matches played
                SUM(s.runs_scored)          AS Total_Runs,   -- Career total runs
                MAX(s.runs_scored)          AS Highest_Score,-- Best individual score
                SUM(s.fours)                AS Total_4s,     -- Total boundaries hit
                SUM(s.sixes)                AS Total_6s,     -- Total sixes hit
                SUM(s.balls_faced)          AS Balls_Faced,  -- Total balls received
                
                -- Strike Rate = (Total Runs / Total Balls) * 100
                -- NULLIF prevents division by zero error
                ROUND(
                    CAST(SUM(s.runs_scored) AS FLOAT) / 
                    NULLIF(SUM(s.balls_faced), 0) * 100, 
                2) AS Strike_Rate,
                
                -- Batting Average = Total Runs / Number of Innings
                ROUND(
                    CAST(SUM(s.runs_scored) AS FLOAT) / 
                    NULLIF(COUNT(s.stat_id), 0), 
                2) AS Average
                
            FROM players p
            -- JOIN connects players table with their match statistics
            JOIN player_match_stats s ON p.player_id = s.player_id
            -- JOIN matches table to allow format filtering
            JOIN matches m ON s.match_id = m.match_id
            
            WHERE 1=1                -- Always true, makes it easy to add AND clauses
            {format_filter}          -- Adds format filter if user selected one
            
            GROUP BY p.player_id     -- Aggregate stats per player
            HAVING Total_Runs > 0    -- Only show players who actually batted
            ORDER BY Total_Runs DESC -- Highest run scorers first
            LIMIT {top_n}            -- Only show top N players
        """
        
        # Execute query and load into a pandas DataFrame
        df_batting = pd.read_sql(batting_query, engine)
        
        if df_batting.empty:
            # Show friendly message if no data found
            st.info("No batting data found. Fetch and save matches first from the Live Match Tracker page.")
        else:
            # Show key metrics at the top as summary cards
            m1, m2, m3, m4 = st.columns(4)  # 4 side-by-side metric cards
            m1.metric("👥 Players",         len(df_batting))
            m2.metric("🏆 Highest Score",   int(df_batting["Highest_Score"].max()))
            m3.metric("🏅 Most Runs",       int(df_batting["Total_Runs"].max()))
            m4.metric("⚡ Best Strike Rate", df_batting["Strike_Rate"].max())
            
            st.divider()  # Horizontal line separator
            
            # Display the full table
            # use_container_width=True makes table stretch full page width
            # hide_index=True removes the 0,1,2... row numbers
            st.dataframe(df_batting, use_container_width=True, hide_index=True)
            
            # Bar chart showing top run scorers visually
            st.markdown("#### 📈 Runs Comparison Chart")
            chart_data = df_batting[["Batsman", "Total_Runs"]].set_index("Batsman")
            st.bar_chart(chart_data)  # Streamlit auto-generates a bar chart
            
    except Exception as e:
        # Show full error so we can debug it
        st.error(f"❌ Batting query error: {e}")

# ════════════════════════════════════════════════════════════════════════════
# TAB 2: BOWLING LEADERBOARD
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("⚾ Top Bowlers")
    
    try:
        bowling_query = f"""
            SELECT 
                p.name           AS Bowler,          -- Player name
                p.team_name      AS Team,             -- Team name
                COUNT(DISTINCT s.match_id) AS Matches,        -- Matches played
                SUM(s.wickets_taken)       AS Total_Wickets,  -- Career wickets
                ROUND(SUM(s.overs_bowled), 1) AS Total_Overs, -- Overs bowled
                SUM(s.runs_conceded)       AS Runs_Conceded,  -- Runs given away
                MAX(s.wickets_taken)       AS Best_Bowling,   -- Best figures in one match
                
                -- Economy Rate = Runs Conceded / Overs Bowled
                -- Lower economy = better bowler (fewer runs per over)
                ROUND(
                    CAST(SUM(s.runs_conceded) AS FLOAT) / 
                    NULLIF(SUM(s.overs_bowled), 0), 
                2) AS Economy_Rate,
                
                -- Bowling Average = Runs Conceded / Wickets Taken
                -- Lower average = better (fewer runs per wicket)
                ROUND(
                    CAST(SUM(s.runs_conceded) AS FLOAT) / 
                    NULLIF(SUM(s.wickets_taken), 0), 
                2) AS Bowling_Average
                
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            JOIN matches m ON s.match_id = m.match_id
            
            WHERE s.overs_bowled > 0   -- Only include players who actually bowled
            {format_filter}            -- Apply format filter if selected
            
            GROUP BY p.player_id
            HAVING Total_Wickets > 0   -- Only show players with at least 1 wicket
            ORDER BY Total_Wickets DESC, Economy_Rate ASC  -- Most wickets first, then best economy
            LIMIT {top_n}
        """
        
        df_bowling = pd.read_sql(bowling_query, engine)
        
        if df_bowling.empty:
            st.info("No bowling data found. Fetch and save matches first.")
        else:
            # Summary metric cards
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("👥 Bowlers",          len(df_bowling))
            m2.metric("🎯 Most Wickets",      int(df_bowling["Total_Wickets"].max()))
            m3.metric("💰 Best Economy",      df_bowling["Economy_Rate"].min())
            m4.metric("📊 Best Avg",          df_bowling["Bowling_Average"].min())
            
            st.divider()
            
            st.dataframe(df_bowling, use_container_width=True, hide_index=True)
            
            # Bar chart for wickets
            st.markdown("#### 📈 Wickets Comparison Chart")
            chart_data = df_bowling[["Bowler", "Total_Wickets"]].set_index("Bowler")
            st.bar_chart(chart_data)
            
    except Exception as e:
        st.error(f"❌ Bowling query error: {e}")