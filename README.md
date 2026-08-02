# 👥 Customer Management Dashboard

A modern, full-stack customer management application built with **FastAPI**, **Streamlit**, and **SQL Server**.

> A complete CRUD application with a web-based dashboard and live database query tool.

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Usage](#-usage)
- [API Endpoints](#-api-endpoints)
- [Project Structure](#-project-structure)
- [Database Schema](#-database-schema)
- [Troubleshooting](#-troubleshooting)
- [Future Enhancements](#-future-enhancements)

---

## ✨ Features

### Dashboard (`Manage Customers`)
- 📊 **Summary Metrics** — View total customers, segments, countries, and total spend
- 🔍 **Search & Filter** — Search by name, email, city, ID; filter by segment
- 📋 **View Records** — Display all customers in a clean table format
- ✏️ **Edit Records** — Update customer information inline
- 🗑️ **Delete Records** — Remove customers from the database
- ➕ **Add New Customers** — Create new customer records with form validation

### Database Query Tool (`DB Query`)
- 🗄️ **Live SQL Editor** — Write and execute custom SQL queries
- 📤 **Result Display** — View query results in a markdown table
- ⚠️ **Error Handling** — Clear error messages for debugging
- 🔒 **Direct DB Access** — Interact with the database directly

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Streamlit Frontend UI                  │
│  (Manage Customers Dashboard + DB Query Tool)          │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP (REST API)
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Backend                      │
│  GET /customers  |  POST /customers  |  PUT /...       │
│  DELETE /...     |  GET /health                        │
└────────────────────────┬────────────────────────────────┘
                         │ pyodbc
                         ▼
┌─────────────────────────────────────────────────────────┐
│               SQL Server Database                       │
│  [customers] table with 12+ columns                    │
└─────────────────────────────────────────────────────────┘
```

---

## 📦 Prerequisites

### System Requirements
- **Windows** (tested on Windows 10/11)
- **Python 3.10+**
- **SQL Server 2019+** running on `localhost:1433`

### SQL Server Setup
Ensure SQL Server is running and accessible with:
- **Server:** `localhost:1433`
- **User:** `sa` (or set `DB_USER` env var)
- **Password:** `hareram@123` (or set `DB_PASSWORD` env var)

### Required Files
- `data/customers_data.xlsx` — Excel file with customer data (will be auto-loaded into DB)

---

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd assignment_one
```

### 2. Create Virtual Environment
```bash
python -m venv hare
hare\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify SQL Server Connection
Ensure SQL Server is running:
```bash
# Test connection (optional)
python get_schema.py
```

---

## 💻 Usage

### Start the Application

```bash
python run_app.py
```

**Output:**
```
INFO:     Started server process [XXXX]
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8001

Started FastAPI and Streamlit. Open http://127.0.0.1:8501
Local URL: http://localhost:8501
```

### Access the Application

1. **Dashboard:** Open browser to `http://localhost:8501`
2. **API Docs:** Open browser to `http://127.0.0.1:8001/docs`

### Manage Customers

1. **View Customers** — Scroll through the customer table
2. **Search** — Use search box to find customers by name, email, city, or ID
3. **Filter by Segment** — Use the segment dropdown to filter records
4. **Edit Customer** — Select a customer and modify their details
5. **Delete Customer** — Select a customer and click "Delete Customer"
6. **Add Customer** — Fill in the form at the bottom and submit

### Execute Database Queries

1. Click **"DB Query"** in the sidebar
2. Write your SQL query in the text area
3. Click **"Execute Query"** button
4. View results in table format

**Example Queries:**
```sql
-- Get all customers in India
SELECT * FROM [dbo].[customers] WHERE [Country] = 'India'

-- Count customers by segment
SELECT [Segment], COUNT(*) as Count FROM [dbo].[customers] GROUP BY [Segment]

-- Find high-value customers
SELECT TOP 10 * FROM [dbo].[customers] ORDER BY [TotalSpend] DESC
```

---

## 🔌 API Endpoints

All endpoints are hosted on `http://127.0.0.1:8001`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/customers` | List all customers |
| `POST` | `/customers` | Create new customer |
| `PUT` | `/customers/{id}` | Update customer |
| `DELETE` | `/customers/{id}` | Delete customer |

### Example Requests

**List Customers:**
```bash
curl http://127.0.0.1:8001/customers
```

**Add Customer:**
```bash
curl -X POST http://127.0.0.1:8001/customers \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "FirstName": "John",
      "LastName": "Doe",
      "Email": "john@example.com",
      "Phone": "9876543210",
      "City": "Mumbai",
      "Country": "India"
    }
  }'
```

**Update Customer:**
```bash
curl -X PUT http://127.0.0.1:8001/customers/1 \
  -H "Content-Type: application/json" \
  -d '{"data": {"FirstName": "Jane"}}'
```

---

## 📁 Project Structure

```
assignment_one/
├── app/
│   ├── main.py              # FastAPI backend (CRUD endpoints)
│   └── streamlit_app.py      # Streamlit frontend UI
├── data/
│   └── customers_data.xlsx   # Source Excel data (auto-imported)
├── hare/                      # Python virtual environment
├── run_app.py                 # Application launcher
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── .gitignore                # Git ignore rules
```

### Key Files

- **`app/main.py`** (165 lines)
  - FastAPI app with CRUD endpoints
  - Database connection & initialization
  - Pydantic models for request validation

- **`app/streamlit_app.py`** (250+ lines)
  - Streamlit dashboard UI
  - Sidebar navigation
  - DB Query tool
  - Customer management forms

- **`run_app.py`** (40 lines)
  - Launcher script
  - Auto-port selection
  - Environment variable setup

---

## 🗄️ Database Schema

**Table:** `[dbo].[customers]`

| Column | Type | Notes |
|--------|------|-------|
| `id` | INT (PK, IDENTITY) | Auto-incrementing primary key |
| `CustomerID` | NVARCHAR(255) | Customer identifier |
| `FirstName` | NVARCHAR(255) | First name |
| `LastName` | NVARCHAR(255) | Last name |
| `Gender` | NVARCHAR(255) | Gender |
| `Age` | NVARCHAR(255) | Age |
| `Email` | NVARCHAR(255) | Email address |
| `Phone` | NVARCHAR(255) | Phone number |
| `City` | NVARCHAR(255) | City |
| `State` | NVARCHAR(255) | State/Province |
| `Country` | NVARCHAR(255) | Country |
| `JoinDate` | NVARCHAR(255) | Join date |
| `Segment` | NVARCHAR(255) | Customer segment |
| `Orders` | NVARCHAR(255) | Number of orders |
| `TotalSpend` | NVARCHAR(255) | Total spending |
| `Satisfaction` | NVARCHAR(255) | Satisfaction rating |

---

## 🐛 Troubleshooting

### Issue: "Data source name not found"
**Cause:** SQL Server is not running or not accessible.
**Solution:**
- Start SQL Server service
- Verify server is running on `localhost:1433`
- Check credentials in `app/main.py`

### Issue: "DLL load failed while importing lib"
**Cause:** Application Control policy blocking native libraries.
**Solution:**
- App has been configured to avoid pyarrow (uses markdown tables instead)
- If issue persists, restart the terminal/app

### Issue: Port already in use
**Cause:** Another process is using port 8000 or 8501.
**Solution:**
- App auto-selects free ports (check output for actual ports)
- Or: `netstat -ano | findstr :8000` and kill process

### Issue: No customers showing up
**Cause:** Excel file not found or database not initialized.
**Solution:**
- Verify `data/customers_data.xlsx` exists
- Check that the first run completed without errors
- Manually load data: Clear the table and restart app

### Issue: "Invalid column name"
**Cause:** Form is sending wrong column names.
**Solution:**
- App has been fixed to use correct column names
- Check database schema with `python get_schema.py`

---

## 🚀 Future Enhancements

- [ ] Add authentication & user roles
- [ ] Implement pagination for large datasets
- [ ] Add data export (CSV, Excel)
- [ ] Customer analytics & charts
- [ ] Bulk operations (import, delete)
- [ ] API rate limiting
- [ ] Automated backups
- [ ] Audit logging
- [ ] Docker containerization
- [ ] CI/CD pipeline

---

## 📄 Environment Variables

Configure via `.env` or system environment:

```bash
DB_SERVER=localhost
DB_PORT=1433
DB_USER=sa
DB_PASSWORD=hareram@123
DB_NAME=customers
API_BASE=http://127.0.0.1:8001
```

---

## 📝 License

This project is open-source and available under the MIT License.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📞 Support

For issues or questions:
1. Check the **Troubleshooting** section above
2. Review logs in the terminal output
3. Verify SQL Server connectivity
4. Check network/firewall settings

**Contact:** 
- **Email:** [hareram2011000@gmail.com](mailto:hareram2011000@gmail.com)
- **GitHub:** [@hareram08](https://github.com/hareram08)
- **Repository:** [https://github.com/hareram08/etl](https://github.com/hareram08/etl)

---

**Happy coding!** 🎉
