# LIFE LINK – Organ Donor Finder (Academic Mini Project)

## Overview
A local administrator-facing information-management prototype for recording consented sample donor records and patient organ requests, filtering records by organ/blood group/city, and tracking request status.

**Important:** This is an academic demo only. It is not connected to hospitals or official registries. It does not assess medical compatibility, determine donor suitability, allocate organs, or replace authorized medical/legal processes. Use fictional data for demonstrations.

## Requirements
- Python 3.10+
- MySQL Server
- A code editor (e.g. VS Code)

## Setup
1. Create a MySQL database:
   `CREATE DATABASE life_link CHARACTER SET utf8mb4;`
2. Open a terminal in this project folder and install packages:
   `python -m venv venv`
   Activate it, then run `pip install -r requirements.txt`.
3. Set environment variables. Example (Windows PowerShell):
   `$env:DATABASE_URL="mysql+pymysql://root:YOUR_PASSWORD@localhost/life_link"`
   `$env:SECRET_KEY="replace-with-a-long-random-secret"`
4. Generate an admin password hash:
   `python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YourDemoPassword'))"`
   Set the printed value as `ADMIN_PASSWORD_HASH`:
   `$env:ADMIN_PASSWORD_HASH="paste-generated-hash"`
5. Create tables:
   `flask --app app init-db`
6. Start:
   `python app.py`
7. Visit `http://127.0.0.1:5000/login`.

## Main modules
- Admin login
- Donor registration with consent confirmation
- Patient request registration
- Search by organ, blood group and city
- Request status update
- Dashboard counts and donor record deletion

## Notes
The included login is a teaching prototype, not production-grade authentication. Before any real deployment, obtain expert security, privacy, legal and clinical review; implement CSRF protection, rate limiting, audit logs, secure cookie settings, backups, access controls and verified consent/data-retention processes. Do not enter real patient or donor information into this demo.
