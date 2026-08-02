#!/bin/bash
cd c:\Users\Lenovo\Desktop\assignment_one

# Initialize git
git init

# Configure git user (if not already configured)
git config user.email "developer@example.com" || git config --global user.email "developer@example.com"
git config user.name "Developer" || git config --global user.name "Developer"

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Customer Management Dashboard - Full-stack FastAPI, Streamlit & SQL Server

Features:
- CRUD operations for customer management
- Advanced dashboard with search and filtering
- Live SQL query tool for database management
- Professional documentation and setup guides"

# Add remote repository
git remote add origin https://github.com/hareram08/etl.git

# Push to GitHub
git branch -M main
git push -u origin main

echo "✅ Successfully pushed to GitHub!"
