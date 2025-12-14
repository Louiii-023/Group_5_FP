import sqlite3
import os
from flask import g

DB_NAME = "inventory.db"

# -----------------------------
# GET DATABASE CONNECTION
# -----------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            DB_NAME,
            timeout=10,               # prevents "database is locked"
            check_same_thread=False   # allows multi-thread access
        )
        g.db.row_factory = sqlite3.Row
    return g.db


# -----------------------------
# CLOSE DATABASE CONNECTION
# -----------------------------
def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# -----------------------------
# INITIALIZE DATABASE
# -----------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # --- PRODUCTS TABLE ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            price REAL NOT NULL DEFAULT 0
        )
    """)

    # --- TRANSACTIONS TABLE ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            date TEXT NOT NULL,
            customer TEXT,
            payment TEXT
        )
    """)
   # --- SUPPLIERS TABLE ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            contact TEXT,
            phone TEXT,
            products_supplied TEXT
        )
    """)


# -----------------------------
# RUN INIT IF DATABASE DOES NOT EXIST
# -----------------------------
if not os.path.exists(DB_NAME):
    init_db()
