import streamlit as st

# 1. Configure the overall page settings
st.set_page_config(
    page_title="Cricbuzz Analytics Hub", 
    layout="wide", 
    page_icon="🏏"
)

# 2. Define the pages from your 'pages' directory
# These MUST match the filenames in your 'pages' folder exactly
home_page = st.Page("pages/home.py", title="Home Overview", icon="🏠", default=True)
live_page = st.Page("pages/live_matches.py", title="Live Match Tracker", icon="📺")
stats_page = st.Page("pages/top_stats.py", title="Player Leaderboard", icon="📊")
sql_page = st.Page("pages/sql_queries.py", title="SQL Analytics Lab", icon="💻")
crud_page = st.Page("pages/crud_operations.py", title="Database Manager (CRUD)", icon="⚙️")

# 3. Create the Sidebar Navigation structure
pg = st.navigation({
    "Main Dashboard": [home_page],
    "Real-Time Data": [live_page],
    "Analytics Deep-Dive": [stats_page, sql_page],
    "System Admin": [crud_page]
})

# 4. Run the application
pg.run()