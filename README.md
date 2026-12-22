# 👥 Customer Management Web App

A full-stack customer management app built with **Python, Streamlit, FastAPI and SQLite**.
It loads customer data from Excel into a database and lets you search, add, edit and delete records,
plus run SQL queries from the browser.

**Live demo:** _add your Streamlit link here_

---

## ✨ Features

**Manage Customers page**
- 📊 Summary metrics: total customers, segments, countries and total spend
- 🔍 Search by name, email, city or ID, and filter by segment
- ✏️ Edit and 🗑️ delete records, ➕ add new customers (with type checks on numbers)

**DB Query page**
- 🗄️ Run SQL `SELECT` queries on the customers table, with example queries
- 🔒 Read-only connection, so queries can't change or delete data

**REST API (FastAPI)**
- `GET /customers`, `POST /customers`, `PUT /customers/{id}`, `DELETE /customers/{id}`, `GET /health`
- Interactive docs at `/docs`

---

## 🏗️ Architecture

```
data/customers_data.xlsx ──(first run)──► SQLite: data/customers.db
                                               ▲            ▲
                                               │            │
                         Streamlit dashboard ──┘            └── FastAPI REST API
                         (app/streamlit_app.py)                 (app/main.py)
                                    both use app/db.py
```

- `app/db.py` holds all database code (create table, load Excel, CRUD, read-only queries).
- The Streamlit app and the API share it, so they always see the same data.
- Column types are enforced: `Age`, `Orders` and `Satisfaction` are integers, `TotalSpend` is a decimal.

---

## 🚀 Run locally

```bash
git clone https://github.com/hareram08/customer-management-web-app.git
cd customer-management-web-app
python -m venv venv
# Windows: venv\Scripts\activate    macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

Open http://localhost:8501. The database file is created automatically on first run.

**To also run the REST API:**
```bash
pip install -r requirements-api.txt
uvicorn app.main:app --reload --port 8000
```
API docs: http://127.0.0.1:8000/docs. Or start both together with `python run_app.py`.

---

## ☁️ Deploy on Streamlit Community Cloud

- Repository: `hareram08/customer-management-web-app`, branch `main`
- Main file: `app/streamlit_app.py`
- Python version: 3.12 (Advanced settings)

No database server or secrets are needed. On the hosted demo, edits are stored in the app's
SQLite file and reset to the Excel data when the app restarts.

---

## 🗄️ Database schema

**Table:** `customers`

| Column | Type |
|---|---|
| `id` | INTEGER (primary key) |
| `CustomerID`, `FirstName`, `LastName`, `Gender`, `Email`, `Phone`, `City`, `State`, `Country`, `JoinDate`, `Segment` | TEXT |
| `Age`, `Orders`, `Satisfaction` | INTEGER |
| `TotalSpend` | REAL |

**Example queries**
```sql
SELECT * FROM customers WHERE Country = 'India';
SELECT Segment, COUNT(*) AS Customers FROM customers GROUP BY Segment;
SELECT FirstName, LastName, TotalSpend FROM customers ORDER BY TotalSpend DESC LIMIT 5;
```

---

## 📁 Project structure

```
customer-management-web-app/
├── app/
│   ├── db.py               # SQLite database layer
│   ├── main.py             # FastAPI REST API
│   └── streamlit_app.py    # Streamlit dashboard
├── data/
│   └── customers_data.xlsx # Source data (sample records)
├── run_app.py              # Starts API + dashboard together (local)
├── requirements.txt        # Dashboard packages (used by Streamlit Cloud)
├── requirements-api.txt    # Extra packages for the API
└── README.md
```

---

## 🔭 Future enhancements

- [ ] Hosted database (e.g. PostgreSQL) so edits persist on the live demo
- [ ] Login and user roles
- [ ] CSV / Excel export
- [ ] Charts for spend by segment and country
- [ ] Pagination for large datasets

---

## 📞 Contact

- **Email:** [hareram2011000@gmail.com](mailto:hareram2011000@gmail.com)
- **GitHub:** [@hareram08](https://github.com/hareram08)
- **Portfolio:** [hareram.website](https://hareram.website)

## 📝 License

MIT License. See [LICENSE](LICENSE).
