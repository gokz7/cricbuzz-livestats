# 🏏 Cricbuzz Analytics Dashboard

An end-to-end Data Engineering project that fetches live cricket data, stores it in a relational SQLite database, and provides deep-dive analytics via a Streamlit web interface.

## 🚀 Features
- **Live Match Tracker:** Real-time ingestion from Cricbuzz API.
- **Automated Pipeline:** Jupyter Notebook for batch-fetching full match scorecards.
- **SQL Analytics Lab:** 25+ advanced queries for player and team performance.
- **Interactive Leaderboards:** Batting and Bowling stats visualized using Pandas.

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **Backend:** Python (Requests, SQLAlchemy)
- **Database:** SQLite
- **Data Source:** RapidAPI (Cricbuzz)

## 📦 Setup
1. Clone the repo: `git clone <your-repo-url>`
2. Install dependencies: `pip install -r requirements.txt`
3. Add your `CRICBUZZ_API_KEY` to a `.env` file.
4. Run the app: `streamlit run main.py`