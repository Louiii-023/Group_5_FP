import sqlite3
from database.db import get_db

def init_transaction_db():
    # Use direct connection for initialization to avoid app context issues
    db = sqlite3.connect("inventory.db")
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            date TEXT NOT NULL,
            customer TEXT,
            payment TEXT,
            supplier_id INTEGER
        )
    """)
    
    # MIGRATION: Ensure supplier_id column exists
    cursor.execute("PRAGMA table_info(transactions)")
    columns = [info[1] for info in cursor.fetchall()]
    if "supplier_id" not in columns:
        cursor.execute("ALTER TABLE transactions ADD COLUMN supplier_id INTEGER")
    
    db.commit()
    db.close()

def add_transaction(product, quantity, total, date, customer, payment, supplier_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO transactions (product, quantity, total, date, customer, payment, supplier_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (product, quantity, total, date, customer, payment, supplier_id))

    db.commit()


def get_all_transactions():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT t.id, t.product, t.quantity, t.total, t.date, t.customer, t.payment, 
               s.name, s.contact, s.phone, s.products_supplied
        FROM transactions t
        LEFT JOIN suppliers s ON t.supplier_id = s.id
        ORDER BY t.id DESC
    """)
    return cursor.fetchall()
