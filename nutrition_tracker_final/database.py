import sqlite3

def get_connection():
    conn = sqlite3.connect("nutrition.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS meals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        food TEXT,
        qty INTEGER,
        calories INTEGER,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()