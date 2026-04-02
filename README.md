🏏 Cricbuzz Analytics & Data Engineering Dashboard
A comprehensive End-to-End Data Engineering Pipeline that extracts real-time cricket data, persists it in a relational warehouse, and visualizes deep-dive analytics.

This project demonstrates a Decoupled Architecture, separating data ingestion (ETL) from user visualization to maximize performance and API cost-efficiency.

🏗️ Project Architecture
The system is built on a three-tier data pipeline:

Ingestion Layer (Extraction): A Jupyter Notebook handles complex JSON parsing from the Cricbuzz API.

Storage Layer (Persistence): A centralized SQLite database managed by a custom SQLAlchemy ORM and an Automated Migration Engine.

Visualization Layer (Presentation): A multi-page Streamlit dashboard that reads local data for sub-second latency.

🚀 Key Features
Live Match Tracking: Real-time data ingestion from RapidAPI.

SQL Analytics Lab: 25+ advanced SQL queries (Window functions, Aggregations, CTEs) for player performance analysis.

Schema Evolution: A custom-built migration engine that patches the database structure without losing historical data.

Normalized Database: Relational mapping of Matches, Players, and granular Match Statistics.

🛠️ Tech Stack
Frontend: Streamlit (Multi-page App)

Data Logic: Python (Pandas, Requests)

Database: SQLite & SQLAlchemy (ORM)

Infrastructure: Dotenv (Credential Management), Pathlib (Path Resolution)

📋 Detailed Setup Guide
1. Prerequisites
Ensure you have Python 3.9+ installed. You will also need a RapidAPI Key from the .

2. Clone and Environment Setup
3. Configure Credentials
Create a .env file in the root directory:

4. Initialize the Database
Before running the app, you must create the database structure and run the migration engine:

This command creates cricket_stats.db and ensures all tables/columns are ready.

🎮 How to Use
Step 1: Harvest Data (The Ingestion Phase)
Open notebooks/data_fetching.ipynb in VS Code or Jupyter. Run all cells to:

Call the Cricbuzz API.

Parse the nested JSON response.

Persist the data into your local database.

Step 2: Launch the Dashboard
Run the following command to start the web interface:

📂 Project Structure
🛡️ Security & Best Practices
Credential Safety: API keys are managed via environment variables and excluded from version control via .gitignore.

Path Integrity: Absolute path resolution ensures the Notebook and Dashboard stay synced to the same database file regardless of execution context.

Idempotency: Ingestion scripts check for unique match_id to prevent data duplication.