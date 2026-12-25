# Data Redundancy Removal System
CodeAlpha Cloud Computing, Task 1.

## Features
- Cleans input (spaces, letter case, phone format)
- Redundant (same email or phone): rejected
- Possible false positive (similar name): needs confirmation
- Unique: saved, with database UNIQUE constraints

## Flow
Browser -> Flask API -> validate -> compare -> database (SQLite locally, PostgreSQL in cloud)

## Run locally
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

## Deploy
Build: `pip install -r requirements.txt`
Start: `gunicorn app:app`
Set the `DATABASE_URL` environment variable to your PostgreSQL URL.

## Note
Demo project: use dummy data only.
