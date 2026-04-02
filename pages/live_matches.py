# ── IMPORTS ───────────────────────────────────────────────────────────────────
import os                             # Utility for interfacing with the operating system environment
import streamlit as st                # Primary framework for developing the interactive web interface
import requests                       # Standard library for executing HTTP requests to the RapidAPI service
import pandas as pd                   # Data manipulation library used for tabular visualization and normalization
from datetime import datetime          # Temporal library for parsing and formatting Unix timestamps
from dotenv import load_dotenv        # Utility to securely ingest sensitive credentials from the .env file
from utils.db_connection import SessionLocal, Match  # Importing the SQLAlchemy session and ORM schema models

# ── LOAD ENVIRONMENT VARIABLES ────────────────────────────────────────────────
load_dotenv()                         # Initializing environment variables from the local .env configuration

# Extracting the API credential to maintain security and avoid hardcoding secrets
API_KEY  = os.getenv("CRICBUZZ_API_KEY")
API_HOST = "cricbuzz-cricket.p.rapidapi.com"  # Defining the target host for the Cricbuzz API gateway

# ── DEFINE ALL 3 API ENDPOINTS ────────────────────────────────────────────────
# Mapping logical match categories to their respective API resource paths
ENDPOINTS = {
    "Live Matches"     : f"https://{API_HOST}/matches/v1/live",     # Resource for ongoing fixtures
    "Recent Matches"   : f"https://{API_HOST}/matches/v1/recent",   # Resource for completed fixtures
    "Upcoming Matches" : f"https://{API_HOST}/matches/v1/upcoming", # Resource for scheduled future fixtures
}

# ── HELPER FUNCTION 1: Build Request Headers ──────────────────────────────────
def get_headers():
    """Generates the authorization headers required for API authentication."""
    if not API_KEY:                   # Critical check for missing environment variables
        st.error("❌ CRICBUZZ_API_KEY not found. Check your .env file.")
        st.stop()                     # Gracefully terminating execution if authentication is missing
    return {
        "x-rapidapi-key" : API_KEY,   # Injecting the secret key for request validation
        "x-rapidapi-host": API_HOST,  # Specifying the target API host for the proxy server
    }

# ── HELPER FUNCTION 2: Convert Timestamp to Human Date ────────────────────────
def convert_timestamp(ms_str):
    """Parses Unix epoch timestamps (ms) into a standardized ISO-8601 date format."""
    try:
        return datetime.fromtimestamp(int(ms_str) / 1000).strftime("%Y-%m-%d")
    except:
        return "Date N/A"             # Fallback mechanism to prevent errors during parsing null values

# ── HELPER FUNCTION 3: Flatten Nested API Response ───────────────────────────
def parse_matches(data):
    """Performs JSON Normalization on deeply nested API structures into a flat list."""
    matches = []                      # Initializing a collection for the flattened data objects
    
    for type_match in data.get("typeMatches", []):
        # Traversing the 'typeMatches' array (e.g., International, League)
        
        for series in type_match.get("seriesMatches", []):
            # Traversing the 'seriesMatches' array within each match type
            
            wrapper = series.get("seriesAdWrapper", {})
            if not wrapper:
                continue              # Filtering out empty wrappers or advertisement objects
            
            for match in wrapper.get("matches", []):
                # Identifying valid match objects containing critical information
                if "matchInfo" in match:
                    matches.append(match)  # Appending validated match objects to the final list
    
    return matches                    # Returning the normalized match collection

# ── HELPER FUNCTION 4: Save One Match to Database ────────────────────────────
def save_match_to_db(m, team1, team2, match_id):
    """Orchestrates data persistence into the SQLite database via the SQLAlchemy ORM."""
    db = SessionLocal()               # Initiating a new database transactional session
    try:
        # Enforcing data integrity by checking for existing primary keys
        existing = db.query(Match).filter(Match.match_id == match_id).first()
        if existing:
            return False, "Already in database."  # Preventing redundant data duplication
        
        # Mapping API fields to the Match relational model attributes
        new_match = Match(
            match_id    = match_id,
            series_name = m.get("seriesName", ""),   
            match_desc  = m.get("matchDesc", ""),    
            match_format= m.get("matchFormat", ""),  
            start_date  = convert_timestamp(m.get("startDate")), 
            status      = m.get("status", ""),        
            team1_name  = team1,                     
            team2_name  = team2,                     
        )
        db.add(new_match)             # Staging the new record for insertion
        db.commit()                   # Executing the transaction to the physical database file
        return True, "Saved successfully."
    
    except Exception as e:
        db.rollback()                 # Reverting changes in the event of a transactional failure
        return False, str(e)
    
    finally:
        db.close()                    # Releasing the database connection back to the pool

# ══════════════════════════════════════════════════════════════════════════════
# PAGE UI STARTS HERE
# ══════════════════════════════════════════════════════════════════════════════

st.title("📡 Live Match Feed")       # Defining the primary interface header
st.markdown("Fetch real-time match data from the Cricbuzz API.")

# Implementing a radio selector for dynamic API endpoint targeting
category = st.radio(
    "Select Category:", 
    list(ENDPOINTS.keys()), 
    horizontal=True 
)

# ── FETCH BUTTON ──────────────────────────────────────────────────────────────
if st.button(f"🚀 Fetch {category}", type="primary"):
    # This block triggers the data ingestion pipeline upon user interaction
    
    with st.spinner("Connecting to Cricbuzz API..."):
        # Utilizing a spinner to enhance UX during asynchronous API calls
        try:
            # Executing the GET request to the selected API endpoint
            r = requests.get(ENDPOINTS[category], headers=get_headers())
            
            # --- Handling API Response Status Codes ---
            if r.status_code == 204:  # Success: No Content available for this category
                st.info("✅ API connected. No live matches right now.")
                st.stop()
            
            elif r.status_code == 429: # Error: API Rate Limit/Quota exceeded
                st.error("❌ API quota exceeded. Create a new RapidAPI account.")
                st.stop()
            
            elif r.status_code != 200: # General Catch-all for API errors
                st.error(f"❌ API error {r.status_code}: {r.text}")
                st.stop()
            
            # --- Successful Data Ingestion ---
            matches = parse_matches(r.json())  # Normalizing the raw JSON payload
            
            # Persisting data into Streamlit session state to handle page reruns
            st.session_state["matches"]  = matches
            st.session_state["category"] = category
            
            if matches:
                st.success(f"✅ Found {len(matches)} {category.lower()}!")
            else:
                st.warning("No matches found. Try a different category.")
        
        except Exception as e:
            st.error(f"❌ Request failed: {e}") # Handling network or system-level exceptions

# ── DISPLAY MATCHES ───────────────────────────────────────────────────────────
# Conditional rendering: Only displays results if the session state contains data
if "matches" in st.session_state and st.session_state["matches"]:
    matches = st.session_state["matches"] 

    # --- Batch Operations Section ---
    if st.button("💾 Save ALL Matches to Database"):
        saved, skipped, errors = 0, 0, 0 # Initializing counters for batch processing metrics
        
        for full_match in matches:
            m     = full_match.get("matchInfo", {})
            mid   = m.get("matchId")
            team1 = m.get("team1", {}).get("teamName", "Unknown")
            team2 = m.get("team2", {}).get("teamName", "Unknown")
            
            # Executing the persistence logic for each match in the collection
            ok, msg = save_match_to_db(m, team1, team2, mid)
            
            if ok:
                saved += 1            # Incrementing successful insertion count
            elif "Already" in msg:
                skipped += 1          # Incrementing skipped count (existing records)
            else:
                errors += 1           # Incrementing error count
        
        # Displaying a summary of the batch processing results
        st.success(f"✅ Saved: {saved} | ⚠️ Already existed: {skipped} | ❌ Errors: {errors}")

    st.divider() 

    # ── DISPLAY EACH MATCH IN AN EXPANDER ────────────────────────────────────
    for full_match in matches:
        m          = full_match.get("matchInfo", {}) 
        score_data = full_match.get("matchScore", {}) # Extracting the score sub-object
        
        team1    = m.get("team1", {}).get("teamName", "Unknown")
        team2    = m.get("team2", {}).get("teamName", "Unknown")
        match_id = m.get("matchId")

        # Implementing a collapsible 'Expander' to maintain clean UI hierarchy
        with st.expander(f"🏏 {team1} vs {team2} — {m.get('status', '')}", expanded=False):
            
            # --- Match Metadata Layout (2 columns) ---
            c1, c2 = st.columns(2)
            with c1:
                st.write(f"**Series:** {m.get('seriesName', 'N/A')}")
                st.write(f"**Format:** {m.get('matchFormat', 'N/A')}")
                st.write(f"**Match:** {m.get('matchDesc', 'N/A')}")
            with c2:
                st.write(f"**Status:** {m.get('status', 'N/A')}")
                st.write(f"**Date:** {convert_timestamp(m.get('startDate'))}")
                st.write(f"**ID:** {match_id}")

            # --- Scoreboard Visualization ---
            if score_data:
                st.markdown("#### 📊 Score")
                
                # Extracting specific innings data for visualization
                t1_score = score_data.get("team1Score", {}).get("inngs1", {})
                t2_score = score_data.get("team2Score", {}).get("inngs1", {})

                sc1, sc2 = st.columns(2)
                with sc1:
                    if t1_score:
                        # Utilizing st.metric for high-impact KPI visualization
                        st.metric(
                            label      = team1,
                            value      = f"{t1_score.get('runs',0)}/{t1_score.get('wickets',0)}",
                            delta      = f"{t1_score.get('overs',0)} ov",
                            delta_color= "off" 
                        )
                    else:
                        st.metric(team1, "Yet to bat")
                
                with sc2:
                    if t2_score:
                        st.metric(
                            label      = team2,
                            value      = f"{t2_score.get('runs',0)}/{t2_score.get('wickets',0)}",
                            delta      = f"{t2_score.get('overs',0)} ov",
                            delta_color= "off"
                        )
                    else:
                        st.metric(team2, "Yet to bat")

                # --- Currently at the Crease: Tabular Data ---
                batsmen = score_data.get("batsman", []) 
                bowlers = score_data.get("bowler", []) 
                
                if batsmen or bowlers:
                    st.markdown("#### ⚡ At the Crease")
                    p1, p2 = st.columns(2)
                    
                    with p1:
                        if batsmen:
                            # Converting player JSON into a Pandas DataFrame for clean rendering
                            bat_df = pd.DataFrame(batsmen).rename(columns={
                                "batName"      : "Batter",
                                "batRuns"      : "R",
                                "batBalls"     : "B",
                                "batFours"     : "4s",
                                "batSixes"     : "6s",
                                "batStrikeRate": "SR"
                            })
                            # Filtering columns to match only available data attributes
                            cols = [c for c in ["Batter","R","B","4s","6s","SR"] if c in bat_df.columns]
                            st.dataframe(bat_df[cols], hide_index=True, use_container_width=True)
                    
                    with p2:
                        if bowlers:
                            # Converting bowler JSON into a Pandas DataFrame
                            bowl_df = pd.DataFrame(bowlers).rename(columns={
                                "bowlName"   : "Bowler",
                                "bowlOvers"  : "O",
                                "bowlMaidens": "M",
                                "bowlRuns"   : "R",
                                "bowlWickets": "W",
                                "bowlEcon"   : "Econ"
                            })
                            cols = [c for c in ["Bowler","O","M","R","W","Econ"] if c in bowl_df.columns]
                            st.dataframe(bowl_df[cols], hide_index=True, use_container_width=True)
                else:
                    st.info("Live player stats unavailable (innings break or API delay).")

            # --- Individual Match Persistence Trigger ---
            if st.button(f"💾 Save This Match", key=f"save_{match_id}"):
                # Utilizing the match_id as a unique key to prevent Streamlit widget conflicts
                ok, msg = save_match_to_db(m, team1, team2, match_id)
                if ok:
                    st.success(f"✅ {msg}")
                else:
                    st.warning(f"⚠️ {msg}")