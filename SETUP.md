# 🚀 Setup Guide

Step-by-step instructions to get the Customer Management Dashboard running on your system.

---

## Prerequisites Checklist

- [ ] Windows 10 or 11
- [ ] Python 3.10+
- [ ] SQL Server 2019+ (Express edition is fine)
- [ ] Git installed
- [ ] Administrator access (for installing dependencies)

---

## Step 1: SQL Server Setup

### Option A: Using SQL Server Express (Recommended)

1. **Download & Install**
   - Download SQL Server Express from: https://www.microsoft.com/en-us/sql-server/sql-server-downloads
   - Run installer and select `Express` edition
   - Use default port `1433`

2. **Enable SQL Server Authentication**
   - During installation, select **"Mixed Mode Authentication"**
   - Set `sa` user password to: `hareram@123`

3. **Start SQL Server**
   ```bash
   # Windows Services → SQL Server → Start
   # Or via SQL Server Management Studio (SSMS)
   ```

4. **Verify Connection** (using SQL Server Management Studio)
   ```
   Server: localhost,1433
   Authentication: SQL Server Authentication
   Login: sa
   Password: hareram@123
   ```

### Option B: Existing SQL Server Instance

If you already have SQL Server running on a different port/credentials:
1. Update `app/main.py` environment variables:
   ```python
   DB_SERVER = os.getenv("DB_SERVER", "localhost")
   DB_PORT = os.getenv("DB_PORT", "1433")
   DB_USER = os.getenv("DB_USER", "sa")
   DB_PASSWORD = os.getenv("DB_PASSWORD", "hareram@123")
   ```

2. Create `.env` file in project root with your credentials:
   ```
   DB_SERVER=your-server
   DB_PORT=your-port
   DB_USER=your-user
   DB_PASSWORD=your-password
   ```

---

## Step 2: Clone Repository

```bash
# Open PowerShell/CMD in desired location
git clone https://github.com/your-username/assignment_one.git
cd assignment_one
```

---

## Step 3: Set Up Python Environment

```bash
# Create virtual environment
python -m venv hare

# Activate virtual environment
# On PowerShell:
hare\Scripts\Activate.ps1

# On Command Prompt:
hare\Scripts\activate.bat
```

**Verify activation:**
```bash
# Your prompt should show (hare) prefix
```

---

## Step 4: Install Dependencies

```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install required packages
pip install -r requirements.txt
```

**Expected output:**
```
Successfully installed fastapi-0.111.0 uvicorn-0.30.0 streamlit-1.36.0 ...
```

---

## Step 5: Prepare Data

1. **Verify Excel file exists:**
   ```bash
   ls data/customers_data.xlsx
   # or
   dir data\customers_data.xlsx  # Windows
   ```

2. **Check file content:**
   - Should contain customer data with columns like:
     - CustomerID, FirstName, LastName, Email, Phone, City, Country, etc.

3. **(Optional) Sample data:**
   - If no Excel file exists, create one with columns:
     ```
     CustomerID | FirstName | LastName | Email | Phone | City | Country | Gender | Age
     CUST00001 | John | Doe | john@example.com | 9876543210 | Mumbai | India | Male | 30
     ```

---

## Step 6: Run the Application

```bash
# Make sure virtual environment is activated
python run_app.py
```

**Expected output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
Started FastAPI and Streamlit. Open http://127.0.0.1:8501

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

---

## Step 7: Access the Application

### Streamlit Dashboard
```
Open browser: http://localhost:8501
```

Features available:
- ✅ Manage Customers page
- ✅ DB Query tool
- ✅ Customer search & filtering
- ✅ Add/Edit/Delete operations

### FastAPI API Documentation
```
Open browser: http://127.0.0.1:8001/docs
```

Interactive API testing:
- ✅ Try GET /customers
- ✅ Try POST /customers (create)
- ✅ Try PUT /customers/{id} (update)
- ✅ Try DELETE /customers/{id} (delete)

---

## Troubleshooting Setup

### Error: "Cannot connect to SQL Server"

**Solution:**
1. Verify SQL Server is running:
   ```bash
   # Windows Services
   Services → SQL Server (MSSQLSERVER) → Check status
   ```

2. Test connection using SQLCMD:
   ```bash
   sqlcmd -S localhost,1433 -U sa -P hareram@123
   # Should show: "1>"
   ```

3. Verify credentials match `app/main.py`

### Error: "ModuleNotFoundError: No module named 'pyodbc'"

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or install specific package
pip install pyodbc==5.2.0
```

### Error: "Port 8501 is already in use"

**Solution:**
- The app auto-selects free ports
- Check the actual port in the output
- Or kill existing process:
  ```bash
  # Windows PowerShell
  Get-Process | Where-Object {$_.ProcessName -eq "python"} | Stop-Process
  ```

### Error: "Excel file not found"

**Solution:**
1. Verify file location:
   ```bash
   ls data/customers_data.xlsx
   ```

2. If missing, create sample Excel:
   - Place `.xlsx` file in `data/` folder
   - Include header row with column names
   - Add at least one data row

3. Restart application to auto-import

---

## Verification Checklist

After setup, verify everything works:

- [ ] `python run_app.py` starts without errors
- [ ] Streamlit dashboard loads at `http://localhost:8501`
- [ ] "Manage Customers" page shows customer data
- [ ] Can search/filter customers
- [ ] Can add a new customer
- [ ] Can edit a customer
- [ ] Can delete a customer
- [ ] "DB Query" page allows SQL queries
- [ ] API docs page loads at `http://127.0.0.1:8001/docs`
- [ ] GET /customers returns data
- [ ] POST/PUT/DELETE endpoints work

---

## Next Steps

1. **Explore Features**
   - Try searching customers by city/name
   - Test the DB Query tool with custom SQL
   - Add a new customer via the form

2. **Customize Data**
   - Update `data/customers_data.xlsx` with your data
   - Restart the app to auto-import

3. **Deploy**
   - See README.md for deployment options
   - Consider Docker containerization
   - Set up CI/CD pipeline

4. **Contribute**
   - Make improvements and submit pull requests
   - Report issues on GitHub

---

## Getting Help

If you encounter issues:

1. **Check Logs**
   - Review terminal output for error messages
   - Look for SQL Server connection errors

2. **Common Issues**
   - SQL Server not running → Start service
   - Port in use → App auto-selects free port
   - Missing dependencies → Run `pip install -r requirements.txt`

3. **Reset Everything**
   ```bash
   # Deactivate virtual environment
   deactivate

   # Delete virtual environment
   Remove-Item -Recurse hare  # PowerShell
   rmdir /s hare              # Command Prompt

   # Start over from Step 3
   ```

---

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [SQL Server Express Download](https://www.microsoft.com/en-us/sql-server/sql-server-downloads)
- [Python virtual environments](https://docs.python.org/3/tutorial/venv.html)

---

**Happy setup! 🎉 If you have any questions, refer to README.md or create an issue on GitHub.**
