# Setup Guide

The app now uses **SQLite**, so there is no database server to install or configure.

1. Install Python 3.10 or newer.
2. Create a virtual environment and install the packages:
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)
   pip install -r requirements.txt
   ```
3. Start the dashboard:
   ```bash
   streamlit run app/streamlit_app.py
   ```
   On first run, `data/customers.db` is created and filled from `data/customers_data.xlsx`.
4. Optional, the REST API:
   ```bash
   pip install -r requirements-api.txt
   uvicorn app.main:app --reload --port 8000
   ```

**Reset the data:** stop the app, delete `data/customers.db`, and start it again.

**Use a different database file:** set the `CUSTOMERS_DB` environment variable to a path (see `.env.example`).
