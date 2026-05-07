import sqlite3

# Connect database
conn = sqlite3.connect("database.db")

cursor = conn.cursor()

# ---------- USERS TABLE ---------- #

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# ---------- HISTORY TABLE ---------- #

cursor.execute("""
CREATE TABLE IF NOT EXISTS history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    score INTEGER,
    found_skills TEXT
)
""")

conn.commit()
conn.close()