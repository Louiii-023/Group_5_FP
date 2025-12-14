from database.db import get_db

# MIGRATION: Ensure products_supplied column exists
def check_supplier_migration():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(suppliers)")
    columns = [info[1] for info in cursor.fetchall()]
    if "products_supplied" not in columns:
        cursor.execute("ALTER TABLE suppliers ADD COLUMN products_supplied TEXT")
        conn.commit()

# Create supplier
def add_supplier(name, contact, phone, products_supplied):
    check_supplier_migration()
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO suppliers (name, contact, phone, products_supplied)
        VALUES (?, ?, ?, ?)
    """, (name, contact, phone, products_supplied))

    conn.commit()


# Update supplier details
def update_supplier(id, name, contact, phone, products_supplied):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE suppliers SET name = ?, contact = ?, phone = ?, products_supplied = ? WHERE id = ?",
        (name, contact, phone, products_supplied, id)
    )
    conn.commit()


# Get all suppliers
def get_all_suppliers():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM suppliers ORDER BY name ASC")
    suppliers = cursor.fetchall()


    return suppliers

# Get supplier by ID
def get_supplier(supplier_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM suppliers WHERE id = ?", (supplier_id,))
    supplier = cursor.fetchone()


    return supplier

# Delete supplier
def delete_supplier(supplier_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM suppliers WHERE id = ?", (supplier_id,))
    conn.commit()


# Find supplier by product name (case-insensitive substring match)
def find_supplier_by_product_name(product_name):
    conn = get_db()
    cursor = conn.cursor()
    
    # enhanced query to find where product_name is in the comma-separated list
    # we'll fetch all and filter in python for safety/simplicity with comma lists
    cursor.execute("SELECT * FROM suppliers")
    suppliers = cursor.fetchall()
    
    for s in suppliers:
        # s[4] is products_supplied string
        if s[4]:
            p_list = [p.strip().lower() for p in s[4].split(",")]
            if product_name.lower() in p_list:
                return s
    return None

