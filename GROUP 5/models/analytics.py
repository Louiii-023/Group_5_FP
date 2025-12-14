from builtins import round
from database.db import get_db

def get_analytics_data():
    conn = get_db()
    cursor = conn.cursor()

    data = {}

    # 1. Total Revenue
    cursor.execute("SELECT SUM(total) FROM transactions")
    res = cursor.fetchone()[0]
    data["total_revenue"] = res if res else 0.0

    # 2. Total Orders (Transactions Count)
    cursor.execute("SELECT COUNT(*) FROM transactions")
    data["total_orders"] = cursor.fetchone()[0]

    # 3. Total Products Sold (Sum of Quantity)
    cursor.execute("SELECT SUM(quantity) FROM transactions")
    res = cursor.fetchone()[0]
    data["total_products_sold"] = res if res else 0

    # 4. Low Stock Alerts (Stock < 10)
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock < 10")
    data["low_stock_count"] = cursor.fetchone()[0]

    # Calculate Avg Order Value
    if data["total_orders"] > 0:
        data["avg_order_value"] = data["total_revenue"] / data["total_orders"]
    else:
        data["avg_order_value"] = 0.0

    # 5. Payment Method Distribution
    # Returns list of tuples: [('Cash', 10), ('GCash', 5)]
    cursor.execute("""
        SELECT payment, COUNT(*) 
        FROM transactions 
        GROUP BY payment 
        ORDER BY COUNT(*) DESC
    """)
    payments = cursor.fetchall()
    
    # Convert to percentage for display if needed, or just raw numbers
    # For now, let's just pass the raw counts and calculate % in template or here
    total_payments = data["total_orders"]
    payment_stats = []
    if total_payments > 0:
        for p in payments:
            method = p[0]
            count = p[1]
            percent = (count / total_payments) * 100
            payment_stats.append({
                "method": method,
                "count": count,
                "percent": round(percent, 1)
            })
    data["payment_stats"] = payment_stats

    # 6. Top Selling Products
    cursor.execute("""
        SELECT product, SUM(quantity) as total_qty 
        FROM transactions 
        GROUP BY product 
        ORDER BY total_qty DESC 
        LIMIT 5
    """)
    # Convert to list of dicts
    top_products = []
    rows = cursor.fetchall()
    for r in rows:
        top_products.append({"name": r[0], "qty": r[1]})
    data["top_products"] = top_products

    # 7. Recent Transactions (Real-Time feed equivalent)
    cursor.execute("SELECT * FROM transactions ORDER BY id DESC LIMIT 5")
    recent = cursor.fetchall()
    # Format: id, product, quantity, total, date, customer, payment
    recent_formatted = []
    for r in recent:
        recent_formatted.append({
            "product": r[1],
            "total": r[3],
            "time": r[4], # Date
            "customer": r[5] if r[5] else "Guest"
        })
    data["recent_transactions"] = recent_formatted

    return data
