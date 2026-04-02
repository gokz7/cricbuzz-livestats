# ── IMPORTS ───────────────────────────────────────────────────────────────────
import streamlit as st                              # Web app framework for UI
import pandas as pd                                 # To display data in tables
from utils.db_connection import SessionLocal, Player, engine  # DB models and engine

# ══════════════════════════════════════════════════════════════════════════════
# PAGE TITLE
# ══════════════════════════════════════════════════════════════════════════════
st.title("⚙️ Database Manager")
st.markdown("Perform **Create, Read, Update, Delete** operations on player records.")

# ── TABS: One tab per CRUD operation ─────────────────────────────────────────
# We split the page into 4 tabs so each operation has its own clean section
tab1, tab2, tab3, tab4 = st.tabs([
    "➕ Add Player",      # CREATE
    "📋 View Players",    # READ
    "✏️ Update Player",   # UPDATE
    "🗑️ Delete Player"    # DELETE
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — CREATE: Add a new player to the database
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("➕ Add New Player")
    st.markdown("Fill in the details below to add a new player to the database.")

    # st.form groups all inputs together so they only submit when button clicked
    # This prevents Streamlit from re-running on every keystroke
    with st.form("add_player_form"):

        # Two columns side by side for cleaner layout
        col1, col2 = st.columns(2)

        with col1:
            # Number input for player ID
            # min_value=1 prevents negative IDs
            new_id = st.number_input(
                "Player ID",
                min_value=1,
                step=1,               # Increments by 1 each click
                help="Must be a unique number not already in the database"
            )

            # Text input for player's full name
            new_name = st.text_input(
                "Full Name",
                placeholder="e.g. Virat Kohli"  # Hint text shown inside the box
            )

        with col2:
            # Text input for team name
            new_team = st.text_input(
                "Team Name",
                placeholder="e.g. India"
            )

            # Dropdown for playing role with predefined options
            new_role = st.selectbox(
                "Playing Role",
                ["Batsman", "Bowler", "All-rounder", "Wicket-keeper", "Unknown"]
            )

        # Submit button — only runs code below when clicked
        submitted = st.form_submit_button("💾 Save Player", type="primary")

    # This block runs only when the form is submitted
    if submitted:
        # Validate that name and team are not empty
        if not new_name.strip() or not new_team.strip():
            st.error("❌ Name and Team cannot be empty.")
        else:
            db = SessionLocal()  # Open database session
            try:
                # Check if a player with this ID already exists
                existing = db.query(Player).filter(Player.player_id == int(new_id)).first()

                if existing:
                    # Don't allow duplicate IDs
                    st.error(f"❌ Player ID {int(new_id)} already exists. Use a different ID.")
                else:
                    # Create new Player object with form values
                    new_player = Player(
                        player_id   = int(new_id),
                        name        = new_name.strip(),   # .strip() removes leading/trailing spaces
                        team_name   = new_team.strip(),
                        playing_role= new_role
                    )
                    db.add(new_player)   # Stage the new record
                    db.commit()          # Write to database file
                    st.success(f"✅ Player **{new_name}** added successfully!")
                    st.balloons()        # Fun celebration animation

            except Exception as e:
                db.rollback()            # Undo changes if error occurred
                st.error(f"❌ Database error: {e}")
            finally:
                db.close()               # Always close session

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — READ: View all players in the database
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("📋 View All Players")

    # Search box to filter players by name
    search = st.text_input(
        "🔍 Search by Name",
        placeholder="Type a player name to filter..."
    )

    # Dropdown to filter by team
    try:
        # Fetch distinct team names from DB for the dropdown
        teams_df   = pd.read_sql("SELECT DISTINCT team_name FROM players ORDER BY team_name", engine)
        team_options = ["All Teams"] + teams_df["team_name"].dropna().tolist()
    except:
        team_options = ["All Teams"]  # Fallback if DB is empty

    filter_team = st.selectbox("Filter by Team", team_options)

    # Build SQL query based on filters
    # Start with base query
    query = "SELECT player_id, name, team_name, playing_role FROM players WHERE 1=1"

    # Add search filter if user typed something
    if search.strip():
        # LIKE '%text%' matches any name containing the search text
        query += f" AND name LIKE '%{search.strip()}%'"

    # Add team filter if user selected a specific team
    if filter_team != "All Teams":
        query += f" AND team_name = '{filter_team}'"

    query += " ORDER BY name"  # Sort alphabetically

    try:
        df = pd.read_sql(query, engine)  # Run query and load into DataFrame

        if df.empty:
            st.info("No players found matching your filters.")
        else:
            # Show total count above the table
            st.caption(f"Showing {len(df)} players")
            st.dataframe(df, use_container_width=True, hide_index=True)

    except Exception as e:
        st.error(f"❌ Error loading players: {e}")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — UPDATE: Edit an existing player's details
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("✏️ Update Player Details")

    # Step 1: User enters the Player ID they want to edit
    update_id = st.number_input(
        "Enter Player ID to Update",
        min_value=1,
        step=1,
        key="update_id"   # key= makes this widget unique (avoids conflicts with other number_inputs)
    )

    # Button to look up the player before showing edit form
    if st.button("🔍 Find Player"):
        db = SessionLocal()
        try:
            # Query for the player with this ID
            player = db.query(Player).filter(Player.player_id == int(update_id)).first()

            if not player:
                st.error(f"❌ No player found with ID {int(update_id)}")
            else:
                # Store found player in session_state so it persists after rerun
                st.session_state["player_to_update"] = {
                    "id"  : player.player_id,
                    "name": player.name,
                    "team": player.team_name,
                    "role": player.playing_role or "Unknown"
                }
                st.success(f"✅ Found: {player.name}")
        except Exception as e:
            st.error(f"❌ Error: {e}")
        finally:
            db.close()

    # Step 2: Show edit form only if player was found
    if "player_to_update" in st.session_state:
        p = st.session_state["player_to_update"]  # Get stored player data
        st.markdown(f"**Editing:** {p['name']} (ID: {p['id']})")

        with st.form("update_player_form"):
            col1, col2 = st.columns(2)

            with col1:
                # Pre-fill inputs with current values so user can see what they're changing
                updated_name = st.text_input("Full Name", value=p["name"])
                updated_team = st.text_input("Team Name", value=p["team"])

            with col2:
                # role_options list for the selectbox
                role_options = ["Batsman","Bowler","All-rounder","Wicket-keeper","Unknown"]

                # Find current role's index so selectbox shows it as selected
                current_index = role_options.index(p["role"]) if p["role"] in role_options else 4

                updated_role = st.selectbox(
                    "Playing Role",
                    role_options,
                    index=current_index  # Show current role as default
                )

            update_submitted = st.form_submit_button("💾 Save Changes", type="primary")

        if update_submitted:
            if not updated_name.strip() or not updated_team.strip():
                st.error("❌ Name and Team cannot be empty.")
            else:
                db = SessionLocal()
                try:
                    # Fetch the player record again to update it
                    player = db.query(Player).filter(Player.player_id == p["id"]).first()

                    if player:
                        # Update fields with new values
                        player.name         = updated_name.strip()
                        player.team_name    = updated_team.strip()
                        player.playing_role = updated_role

                        db.commit()  # Save changes to database

                        st.success(f"✅ Player **{updated_name}** updated successfully!")

                        # Clear session state so form resets after update
                        del st.session_state["player_to_update"]

                except Exception as e:
                    db.rollback()
                    st.error(f"❌ Update failed: {e}")
                finally:
                    db.close()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — DELETE: Remove a player from the database
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("🗑️ Delete Player")

    # Warning so user knows this is permanent
    st.warning("⚠️ Deleting a player also removes all their match statistics. This cannot be undone.")

    # Step 1: Enter player ID
    delete_id = st.number_input(
        "Enter Player ID to Delete",
        min_value=1,
        step=1,
        key="delete_id"   # Unique key to avoid widget ID conflicts
    )

    # Button to look up player before confirming delete
    if st.button("🔍 Find Player to Delete"):
        db = SessionLocal()
        try:
            player = db.query(Player).filter(Player.player_id == int(delete_id)).first()

            if not player:
                st.error(f"❌ No player found with ID {int(delete_id)}")
            else:
                # Store player info in session_state for confirmation step
                st.session_state["player_to_delete"] = {
                    "id"  : player.player_id,
                    "name": player.name,
                    "team": player.team_name
                }
        except Exception as e:
            st.error(f"❌ Error: {e}")
        finally:
            db.close()

    # Step 2: Show confirmation before actually deleting
    if "player_to_delete" in st.session_state:
        p = st.session_state["player_to_delete"]

        # Show player details in a red info box as confirmation
        st.error(f"⚠️ You are about to delete: **{p['name']}** ({p['team']}) — ID: {p['id']}")

        # Two buttons side by side: Confirm and Cancel
        col1, col2 = st.columns(2)

        with col1:
            # Red confirm button — type="primary" makes it stand out
            if st.button("🗑️ Yes, Delete Permanently", type="primary"):
                db = SessionLocal()
                try:
                    player = db.query(Player).filter(Player.player_id == p["id"]).first()

                    if player:
                        db.delete(player)  # Mark player for deletion
                        db.commit()         # Execute the deletion

                        st.success(f"✅ Player **{p['name']}** deleted successfully.")

                        # Clear session state so confirmation box disappears
                        del st.session_state["player_to_delete"]

                except Exception as e:
                    db.rollback()
                    st.error(f"❌ Delete failed: {e}")
                finally:
                    db.close()

        with col2:
            # Cancel button — clears the confirmation without deleting
            if st.button("❌ Cancel"):
                del st.session_state["player_to_delete"]  # Remove from session
                st.info("Delete cancelled.")
                st.rerun()  # Refresh page to clear the confirmation box

# ══════════════════════════════════════════════════════════════════════════════
# BOTTOM SECTION — Live DB Stats
# Shows current counts so user can verify operations worked
# ══════════════════════════════════════════════════════════════════════════════
st.divider()
st.markdown("### 📊 Current Database Stats")

try:
    # Run 3 COUNT queries and display as metric cards
    total_players = pd.read_sql("SELECT COUNT(*) as c FROM players", engine).iloc[0, 0]
    total_matches = pd.read_sql("SELECT COUNT(*) as c FROM matches",  engine).iloc[0, 0]
    total_stats   = pd.read_sql("SELECT COUNT(*) as c FROM player_match_stats", engine).iloc[0, 0]

    # iloc[0,0] gets the first row, first column value from the DataFrame

    m1, m2, m3 = st.columns(3)
    m1.metric("👥 Total Players", total_players)  # Shows count as a card
    m2.metric("🏏 Total Matches",  total_matches)
    m3.metric("📈 Total Stats",    total_stats)

except Exception as e:
    st.error(f"❌ Could not load stats: {e}")