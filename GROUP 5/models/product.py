from database.db import get_db
from builtins import float, int
# Create product
def add_product(name, stock, price):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO products (name, stock, price)
        VALUES (?, ?, ?)
    """, (name, stock, price))

    conn.commit()
    conn.commit()

# Update product details
def update_product(id, name, stock, price):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE products SET name = ?, stock = ?, price = ? WHERE id = ?",
        (name, int(stock), float(price), id)  # Ensure 'float' and 'int' are not shadowed elsewhere in the code
    )
    conn.commit()


# Get all products
def get_all_products():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products ORDER BY name ASC")
    products = cursor.fetchall()

    return products

# Get product by ID
def get_product(product_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()

    return product

# Delete product
def delete_product(product_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.commit()

# Deduct stock when purchased
def deduct_stock(product_id, quantity):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products 
        SET stock = stock - ?
        WHERE id = ? AND stock >= ?
    """, (quantity, product_id, quantity))

    conn.commit()
    conn.commit()
