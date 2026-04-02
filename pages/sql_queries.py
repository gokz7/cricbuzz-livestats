# ── IMPORTS ───────────────────────────────────────────────────────────────────
import streamlit as st                    # Web app framework for UI
import pandas as pd                       # To display SQL results as tables
from utils.db_connection import engine    # Database engine for running queries

# ══════════════════════════════════════════════════════════════════════════════
# PAGE TITLE
# ══════════════════════════════════════════════════════════════════════════════
st.title("🔍 SQL Queries & Analytics")
st.markdown("25 queries across Beginner, Intermediate, and Advanced levels.")

# ══════════════════════════════════════════════════════════════════════════════
# QUERIES DICTIONARY
# Each query has:
#   - level: Beginner / Intermediate / Advanced
#   - desc:  Plain English description of what the query does
#   - sql:   The actual SQL query string
#   - param: (optional) If "team", shows a team selector dropdown
# ══════════════════════════════════════════════════════════════════════════════
queries = {

    # ── BEGINNER QUERIES (Q1 to Q8) ───────────────────────────────────────────
    # These use basic SELECT, WHERE, GROUP BY, ORDER BY

    "Q1 - Players by Team": {
        "level": "Beginner",
        "desc" : "Find all players for a selected team.",
        "sql"  : """
            SELECT name, playing_role, team_name
            FROM players
            WHERE team_name = '{team}'
        """,
        "param": "team"   # Special flag — tells UI to show a team dropdown
    },

    "Q2 - Recent Matches": {
        "level": "Beginner",
        "desc" : "Show recent matches sorted by date.",
        "sql"  : """
            SELECT match_desc, team1_name, team2_name,
                   match_format, start_date, status
            FROM matches
            ORDER BY start_date DESC
            LIMIT 20
        """
    },

    "Q3 - Top 10 Run Scorers": {
        "level": "Beginner",
        "desc" : "Top 10 highest run scorers across all matches.",
        "sql"  : """
            SELECT p.name          AS Player,
                   p.team_name     AS Team,
                   SUM(s.runs_scored)                    AS Total_Runs,
                   ROUND(AVG(NULLIF(s.runs_scored,0)),2) AS Avg_Runs,
                   MAX(s.runs_scored)                    AS Highest_Score
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            GROUP BY p.player_id
            ORDER BY Total_Runs DESC
            LIMIT 10
        """
    },

    "Q4 - Matches Played Per Team Per Format": {
        "level": "Beginner",
        "desc" : "How many matches each team played in each format.",
        "sql"  : """
            SELECT DISTINCT team1_name AS Team,
                   match_format       AS Format,
                   COUNT(*)           AS Matches_Played
            FROM matches
            GROUP BY team1_name, match_format
            ORDER BY Matches_Played DESC
        """
    },

    "Q5 - Team Win Count": {
        "level": "Beginner",
        "desc" : "Count how many matches each team has won.",
        "sql"  : """
            SELECT team1_name AS Team, COUNT(*) AS Wins
            FROM matches
            WHERE status LIKE '%won%'
              AND status LIKE '%' || team1_name || '%'
            GROUP BY team1_name

            UNION

            SELECT team2_name AS Team, COUNT(*) AS Wins
            FROM matches
            WHERE status LIKE '%won%'
              AND status LIKE '%' || team2_name || '%'
            GROUP BY team2_name

            ORDER BY Wins DESC
        """
    },

    "Q6 - Players Per Role": {
        "level": "Beginner",
        "desc" : "Count players grouped by playing role.",
        "sql"  : """
            SELECT
                CASE
                    WHEN playing_role IS NULL OR playing_role = '' THEN 'Unknown'
                    ELSE playing_role
                END AS Role,
                COUNT(*) AS Player_Count
            FROM players
            GROUP BY Role
            ORDER BY Player_Count DESC
        """
    },

    "Q7 - Highest Score Per Format": {
        "level": "Beginner",
        "desc" : "Highest individual batting score in each cricket format.",
        "sql"  : """
            SELECT m.match_format   AS Format,
                   p.name           AS Player,
                   MAX(s.runs_scored) AS Highest_Score
            FROM player_match_stats s
            JOIN players p ON s.player_id = p.player_id
            JOIN matches  m ON s.match_id  = m.match_id
            GROUP BY m.match_format
            ORDER BY Highest_Score DESC
        """
    },

    "Q8 - Series in 2024": {
        "level": "Beginner",
        "desc" : "All cricket series that started in 2024.",
        "sql"  : """
            SELECT DISTINCT series_name, match_format,
                   MIN(start_date) AS Start_Date,
                   COUNT(*)        AS Total_Matches
            FROM matches
            WHERE start_date LIKE '2024%'
            GROUP BY series_name, match_format
            ORDER BY Start_Date
        """
    },

    # ── INTERMEDIATE QUERIES (Q9 to Q16) ──────────────────────────────────────
    # These use JOINs, subqueries, HAVING, aggregate functions

    "Q9 - All-Rounders (1000+ runs & 50+ wickets)": {
        "level": "Intermediate",
        "desc" : "Players with 1000+ runs AND 50+ wickets.",
        "sql"  : """
            SELECT p.name        AS Player,
                   p.team_name   AS Team,
                   SUM(s.runs_scored)   AS Total_Runs,
                   SUM(s.wickets_taken) AS Total_Wickets
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            GROUP BY p.player_id
            HAVING Total_Runs > 1000 AND Total_Wickets > 50
            ORDER BY Total_Runs DESC
        """
    },

    "Q10 - Last 20 Completed Matches": {
        "level": "Intermediate",
        "desc" : "Details of the last 20 completed matches.",
        "sql"  : """
            SELECT match_desc, team1_name, team2_name,
                   match_format, status, start_date
            FROM matches
            WHERE status NOT LIKE '%yet%'
              AND status NOT LIKE '%rain%'
              AND status != ''
            ORDER BY start_date DESC
            LIMIT 20
        """
    },

    "Q11 - Player Performance by Format": {
        "level": "Intermediate",
        "desc" : "Each player's total runs per cricket format.",
        "sql"  : """
            SELECT p.name          AS Player,
                   m.match_format  AS Format,
                   COUNT(DISTINCT s.match_id)          AS Matches,
                   SUM(s.runs_scored)                  AS Total_Runs,
                   ROUND(AVG(NULLIF(s.runs_scored,0)),2) AS Avg_Runs
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            JOIN matches m            ON s.match_id  = m.match_id
            GROUP BY p.player_id, m.match_format
            HAVING Matches >= 2
            ORDER BY p.name, Total_Runs DESC
        """
    },

    "Q12 - Home vs Away Performance": {
        "level": "Intermediate",
        "desc" : "Team win counts based on home/away.",
        "sql"  : """
            SELECT team1_name AS Team,
                   COUNT(*)   AS Home_Wins
            FROM matches
            WHERE status LIKE '%' || team1_name || '%won%'
               OR status LIKE '%won%' || team1_name || '%'
            GROUP BY team1_name
            ORDER BY Home_Wins DESC
        """
    },

    "Q13 - Top Individual Batting Scores": {
        "level": "Intermediate",
        "desc" : "Players who scored 50+ in a single match innings.",
        "sql"  : """
            SELECT m.match_desc    AS Match,
                   p.name          AS Player,
                   s.runs_scored   AS Runs,
                   s.balls_faced   AS Balls,
                   m.team1_name, m.team2_name
            FROM player_match_stats s
            JOIN players p ON s.player_id = p.player_id
            JOIN matches  m ON s.match_id  = m.match_id
            WHERE s.runs_scored >= 50
            ORDER BY s.runs_scored DESC
            LIMIT 20
        """
    },

    "Q14 - Best Bowling Economy": {
        "level": "Intermediate",
        "desc" : "Bowlers with best economy rate (min 3 overs bowled).",
        "sql"  : """
            SELECT p.name        AS Bowler,
                   p.team_name   AS Team,
                   COUNT(DISTINCT s.match_id)    AS Matches,
                   ROUND(SUM(s.overs_bowled),1)  AS Total_Overs,
                   SUM(s.wickets_taken)           AS Total_Wickets,
                   SUM(s.runs_conceded)           AS Runs_Conceded,
                   ROUND(
                       CAST(SUM(s.runs_conceded) AS FLOAT) /
                       NULLIF(SUM(s.overs_bowled),0)
                   ,2) AS Economy
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            WHERE s.overs_bowled >= 3
            GROUP BY p.player_id
            HAVING Matches >= 1
            ORDER BY Economy ASC, Total_Wickets DESC
        """
    },

    "Q15 - Close Match Performers": {
        "level": "Intermediate",
        "desc" : "Players with best average in close matches.",
        "sql"  : """
            SELECT p.name        AS Player,
                   p.team_name   AS Team,
                   COUNT(DISTINCT s.match_id)  AS Close_Matches,
                   ROUND(AVG(s.runs_scored),2) AS Avg_Runs,
                   SUM(s.wickets_taken)         AS Total_Wickets
            FROM player_match_stats s
            JOIN players p ON s.player_id = p.player_id
            JOIN matches  m ON s.match_id  = m.match_id
            WHERE (
                m.status LIKE '%by % runs%'
                AND CAST(
                    SUBSTR(m.status, INSTR(m.status,'by ')+3,
                    INSTR(m.status||' ',' ',INSTR(m.status,'by ')+3)
                    - INSTR(m.status,'by ')-3)
                AS INTEGER) < 50
            )
            OR (
                m.status LIKE '%by % wickets%'
                AND CAST(SUBSTR(m.status, INSTR(m.status,'by ')+3, 2) AS INTEGER) < 5
            )
            GROUP BY p.player_id
            ORDER BY Avg_Runs DESC
            LIMIT 20
        """
    },

    "Q16 - Year-wise Batting Trends": {
        "level": "Intermediate",
        "desc" : "Player batting averages by year from 2020 onwards.",
        "sql"  : """
            SELECT p.name                      AS Player,
                   SUBSTR(m.start_date,1,4)    AS Year,
                   COUNT(DISTINCT s.match_id)  AS Matches,
                   SUM(s.runs_scored)           AS Total_Runs,
                   ROUND(AVG(s.runs_scored),2)  AS Avg_Runs
            FROM player_match_stats s
            JOIN players p ON s.player_id = p.player_id
            JOIN matches  m ON s.match_id  = m.match_id
            WHERE m.start_date >= '2020'
            GROUP BY p.player_id, Year
            HAVING Matches >= 2
            ORDER BY Year DESC, Total_Runs DESC
        """
    },

    # ── ADVANCED QUERIES (Q17 to Q25) ─────────────────────────────────────────
    # These use Window Functions, CTEs (WITH clause), complex calculations

    "Q17 - Toss Advantage Analysis": {
        "level": "Advanced",
        "desc" : "Win percentage analysis by match format.",
        "sql"  : """
            SELECT
                match_format AS Format,
                COUNT(*) AS Total_Matches,
                SUM(CASE WHEN status LIKE '%' || team1_name || '%' THEN 1 ELSE 0 END) AS Team1_Wins,
                SUM(CASE WHEN status LIKE '%' || team2_name || '%' THEN 1 ELSE 0 END) AS Team2_Wins,
                ROUND(100.0 *
                    SUM(CASE WHEN status LIKE '%' || team1_name || '%' THEN 1 ELSE 0 END)
                    / NULLIF(COUNT(*),0)
                ,1) AS Team1_Win_Pct
            FROM matches
            WHERE status LIKE '%won%'
            GROUP BY match_format
            ORDER BY Total_Matches DESC
        """
    },

    "Q18 - Most Economical Bowlers": {
        "level": "Advanced",
        "desc" : "Best economy rates in limited-overs cricket.",
        "sql"  : """
            SELECT p.name        AS Bowler,
                   p.team_name   AS Team,
                   COUNT(DISTINCT s.match_id)   AS Matches,
                   ROUND(SUM(s.overs_bowled),1) AS Total_Overs,
                   SUM(s.wickets_taken)          AS Wickets,
                   SUM(s.runs_conceded)          AS Runs,
                   ROUND(
                       CAST(SUM(s.runs_conceded) AS FLOAT) /
                       NULLIF(SUM(s.overs_bowled),0)
                   ,2) AS Economy
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            JOIN matches m            ON s.match_id  = m.match_id
            WHERE m.match_format IN ('ODI','T20I','T20')
              AND s.overs_bowled > 0
            GROUP BY p.player_id
            HAVING Matches >= 2
            ORDER BY Economy ASC
            LIMIT 20
        """
    },

    "Q19 - Most Consistent Batsmen": {
        "level": "Advanced",
        "desc" : "Lowest standard deviation = most consistent scorer.",
        "sql"  : """
            SELECT p.name        AS Player,
                   p.team_name   AS Team,
                   COUNT(s.stat_id)              AS Innings,
                   ROUND(AVG(s.runs_scored),2)   AS Avg_Runs,
                   ROUND(
                       SQRT(
                           AVG(s.runs_scored * s.runs_scored) -
                           AVG(s.runs_scored) * AVG(s.runs_scored)
                       )
                   ,2) AS Std_Dev,
                   MAX(s.runs_scored) AS Highest
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            WHERE s.balls_faced >= 10
            GROUP BY p.player_id
            HAVING Innings >= 3
            ORDER BY Std_Dev ASC, Avg_Runs DESC
            LIMIT 20
        """
    },

    "Q20 - Format-wise Match Count & Average": {
        "level": "Advanced",
        "desc" : "Player match count and batting average per format.",
        "sql"  : """
            SELECT p.name        AS Player,
                   p.team_name   AS Team,
                   SUM(CASE WHEN m.match_format='TEST'              THEN 1 ELSE 0 END) AS Test_Matches,
                   SUM(CASE WHEN m.match_format='ODI'               THEN 1 ELSE 0 END) AS ODI_Matches,
                   SUM(CASE WHEN m.match_format IN ('T20I','T20')   THEN 1 ELSE 0 END) AS T20_Matches,
                   COUNT(DISTINCT s.match_id)   AS Total_Matches,
                   ROUND(AVG(s.runs_scored),2)  AS Overall_Avg
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            JOIN matches m            ON s.match_id  = m.match_id
            GROUP BY p.player_id
            HAVING Total_Matches >= 3
            ORDER BY Total_Matches DESC
        """
    },

    "Q21 - Comprehensive Player Ranking": {
        "level": "Advanced",
        "desc" : "Weighted score combining batting + bowling performance.",
        "sql"  : """
            SELECT p.name      AS Player,
                   p.team_name AS Team,
                   ROUND(
                       SUM(s.runs_scored) * 0.01 +
                       AVG(s.runs_scored) * 0.5
                   ,2) AS Batting_Points,
                   ROUND(
                       SUM(s.wickets_taken) * 2 +
                       (6 - NULLIF(
                           CAST(SUM(s.runs_conceded) AS FLOAT) /
                           NULLIF(SUM(s.overs_bowled),0)
                       ,0)) * 2
                   ,2) AS Bowling_Points,
                   ROUND(
                       (SUM(s.runs_scored) * 0.01 + AVG(s.runs_scored) * 0.5) +
                       (SUM(s.wickets_taken) * 2 +
                       (6 - NULLIF(
                           CAST(SUM(s.runs_conceded) AS FLOAT) /
                           NULLIF(SUM(s.overs_bowled),0)
                       ,0)) * 2)
                   ,2) AS Total_Score
            FROM players p
            JOIN player_match_stats s ON p.player_id = s.player_id
            GROUP BY p.player_id
            ORDER BY Total_Score DESC
            LIMIT 20
        """
    },

    "Q22 - Head to Head Analysis": {
        "level": "Advanced",
        "desc" : "Head-to-head win record between team pairs.",
        "sql"  : """
            SELECT team1_name AS Team_A,
                   team2_name AS Team_B,
                   COUNT(*)   AS Total_Matches,
                   SUM(CASE
                       WHEN status LIKE '%' || team1_name || '%won%'
                         OR status LIKE '%won%' || team1_name || '%'
                       THEN 1 ELSE 0 END) AS Team_A_Wins,
                   SUM(CASE
                       WHEN status LIKE '%' || team2_name || '%won%'
                         OR status LIKE '%won%' || team2_name || '%'
                       THEN 1 ELSE 0 END) AS Team_B_Wins
            FROM matches
            WHERE status LIKE '%won%'
            GROUP BY team1_name, team2_name
            HAVING Total_Matches >= 2
            ORDER BY Total_Matches DESC
        """
    },

    "Q23 - Recent Player Form": {
        "level": "Advanced",
        "desc" : "Categorize players as Excellent/Good/Average/Poor form.",
        "sql"  : """
            WITH recent AS (
                -- CTE: Pre-calculate stats per player
                SELECT s.player_id,
                       AVG(s.runs_scored)  AS Avg_Runs,
                       MAX(s.runs_scored)  AS Best_Score,
                       COUNT(CASE WHEN s.runs_scored >= 50 THEN 1 END) AS Fifties,
                       COUNT(s.stat_id)    AS Innings
                FROM player_match_stats s
                GROUP BY s.player_id
            )
            SELECT p.name        AS Player,
                   p.team_name   AS Team,
                   ROUND(r.Avg_Runs,2) AS Avg_Runs,
                   r.Best_Score,
                   r.Fifties,
                   r.Innings,
                   CASE
                       WHEN r.Avg_Runs >= 50 THEN 'Excellent Form'
                       WHEN r.Avg_Runs >= 30 THEN 'Good Form'
                       WHEN r.Avg_Runs >= 15 THEN 'Average Form'
                       ELSE                       'Poor Form'
                   END AS Form_Category
            FROM recent r
            JOIN players p ON r.player_id = p.player_id
            WHERE r.Innings >= 3
            ORDER BY r.Avg_Runs DESC
        """
    },

    "Q24 - Top Scorer Per Match": {
        "level": "Advanced",
        "desc" : "Highest individual score in each match.",
        "sql"  : """
            SELECT m.match_desc  AS Match,
                   m.team1_name,
                   m.team2_name,
                   p.name        AS Top_Scorer,
                   s.runs_scored AS Runs,
                   s.balls_faced AS Balls,
                   s.fours       AS Fours,
                   s.sixes       AS Sixes
            FROM player_match_stats s
            JOIN players p ON s.player_id = p.player_id
            JOIN matches  m ON s.match_id  = m.match_id
            WHERE s.runs_scored = (
                -- Subquery: find the max score in this specific match
                SELECT MAX(s2.runs_scored)
                FROM player_match_stats s2
                WHERE s2.match_id = s.match_id
            )
            ORDER BY s.runs_scored DESC
            LIMIT 20
        """
    },

    "Q25 - Career Trajectory Analysis": {
        "level": "Advanced",
        "desc" : "Is each player's career Ascending, Declining or Stable?",
        "sql"  : """
            WITH career AS (
                -- CTE 1: Monthly average runs per player
                SELECT s.player_id,
                       SUBSTR(m.start_date,1,7) AS Month,
                       AVG(s.runs_scored)        AS Avg_Runs,
                       COUNT(*)                  AS Matches
                FROM player_match_stats s
                JOIN matches m ON s.match_id = m.match_id
                GROUP BY s.player_id, Month
            ),
            summary AS (
                -- CTE 2: Summarise career stats per player
                SELECT player_id,
                       COUNT(DISTINCT Month) AS Active_Months,
                       MIN(Avg_Runs)          AS Min_Avg,
                       MAX(Avg_Runs)          AS Max_Avg,
                       AVG(Avg_Runs)          AS Overall_Avg
                FROM career
                GROUP BY player_id
                HAVING Active_Months >= 2
            )
            SELECT p.name        AS Player,
                   p.team_name   AS Team,
                   ROUND(s.Overall_Avg,2) AS Career_Avg,
                   s.Active_Months,
                   CASE
                       WHEN s.Max_Avg - s.Min_Avg > 20 AND s.Overall_Avg > 30 THEN 'Career Ascending'
                       WHEN s.Max_Avg - s.Min_Avg > 20 AND s.Overall_Avg < 20 THEN 'Career Declining'
                       ELSE 'Career Stable'
                   END AS Career_Phase
            FROM summary s
            JOIN players p ON s.player_id = p.player_id
            ORDER BY s.Overall_Avg DESC
        """
    },
}

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR FILTER
# ══════════════════════════════════════════════════════════════════════════════
level_filter = st.sidebar.selectbox(
    "Filter by Level",                          # Label shown above dropdown
    ["All", "Beginner", "Intermediate", "Advanced"]  # Options
)

# Filter the queries dict based on selected level
# If "All" is selected, show everything
filtered = {
    k: v for k, v in queries.items()
    if level_filter == "All" or v.get("level") == level_filter
}

# ══════════════════════════════════════════════════════════════════════════════
# QUERY SELECTOR
# ══════════════════════════════════════════════════════════════════════════════
selected = st.selectbox(
    "Select Query",          # Label
    list(filtered.keys())    # Show only filtered query names
)

q = filtered[selected]  # Get the full query dict for selected query

# Show level badge and description
st.markdown(f"**Level:** `{q.get('level')}` | **Description:** {q.get('desc')}")

# ══════════════════════════════════════════════════════════════════════════════
# HANDLE PARAMETERISED QUERIES (Q1 needs a team name)
# ══════════════════════════════════════════════════════════════════════════════
sql = q["sql"]  # Get the SQL string

if q.get("param") == "team":
    # Fetch all distinct team names from DB for the dropdown
    teams    = pd.read_sql("SELECT DISTINCT team_name FROM players ORDER BY team_name", engine)
    team_list = teams["team_name"].dropna().tolist()  # Convert to Python list
    
    chosen = st.selectbox("Select Team", team_list)   # Show team dropdown
    sql    = sql.replace("{team}", chosen)             # Inject team into SQL

# ══════════════════════════════════════════════════════════════════════════════
# RUN BUTTON
# ══════════════════════════════════════════════════════════════════════════════
if st.button("▶ Run Query"):
    try:
        df = pd.read_sql(sql, engine)  # Execute SQL and load into DataFrame
        
        if df.empty:
            # No results — show friendly message
            st.info("No results found. DB may need more data.")
        else:
            # Show the results table
            st.dataframe(df, use_container_width=True)
            st.caption(f"{len(df)} rows returned")  # Show row count below table
            
    except Exception as e:
        st.error(f"Query error: {e}")  # Show full error for debugging

# ══════════════════════════════════════════════════════════════════════════════
# VIEW SQL EXPANDER
# Shows the raw SQL so user/evaluator can inspect the query
# ══════════════════════════════════════════════════════════════════════════════
with st.expander("📄 View SQL"):
    st.code(sql, language="sql")  # Syntax highlighted SQL code block