from builtins import Exception, float, int, len, print, range
from flask import Flask, render_template, request, redirect, url_for, session, flash
from models.product import (
    get_all_products, add_product,
    get_product, update_product,
    delete_product
)
from models.supplier import (
    get_all_suppliers, add_supplier,
    get_supplier, update_supplier,
    delete_supplier as model_delete_supplier,
    find_supplier_by_product_name
)
from database.db import init_db, get_db, close_db
from models.transaction import add_transaction as model_add_transaction, get_all_transactions, init_transaction_db
from models.user import init_user_db, register_user, authenticate_user
app = Flask(__name__)
app.secret_key = "your_secret_key_here"

# Initialize database
with app.app_context():
    init_db()
    init_user_db()
    init_transaction_db()

# ============================
# LOGIN PROTECTION
# ============================
@app.before_request
def require_login():
    allowed_routes = ['login', 'register', 'static', 'add_user']
    if request.endpoint not in allowed_routes and 'user' not in session:
        return redirect(url_for('login'))

# ============================
# HOME DASHBOARD
# ============================
@app.route("/")
def dashboard():
    receipt = session.pop('receipt', None)
    products = get_all_products()
    suppliers = get_all_suppliers()
    return render_template("dashboard.html", products=products, suppliers=suppliers, receipt=receipt)


# ============================
# INVENTORY PAGE (VIEW)
# ============================
@app.route("/inventory")
def inventory():
    products = get_all_products()
    return render_template("inventory.html", products=products)


# ============================
# ADD PRODUCT
# ============================
@app.route("/inventory/add", methods=["POST"])
def inventory_add():
    name = request.form.get("name")
    stock = int(request.form.get("stock"))
    price = float(request.form.get("price"))

    add_product(name, stock, price)
    return redirect("/inventory")


# ============================
# EDIT PRODUCT PAGE
# ============================
@app.route("/inventory/edit/<int:id>")
def inventory_edit_page(id):
    product = get_product(id)
    return render_template("edit_product.html", product=product)


# ============================
# UPDATE PRODUCT
# ============================
@app.route("/inventory/update/<int:id>", methods=["POST"])
def inventory_update(id):
    name = request.form.get("name")
    stock = request.form.get("stock")
    price = request.form.get("price")

    update_product(id, name, stock, price)
    return redirect("/inventory")


# ============================
# DELETE PRODUCT
# ============================
@app.post("/inventory/delete/<int:prod_id>")
def delete_product(prod_id):
    from database.db import get_db

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM products WHERE id = ?", (prod_id,))
    conn.commit()

    return redirect("/inventory")



# ============================
# TRANSACTIONS PAGE
# ============================
@app.route("/transactions")
def transactions_page():
    transactions = get_all_transactions()
    return render_template("transactions.html", transactions=transactions)


# ============================
# ADD TRANSACTION + RECEIPT
# ============================
@app.route("/record", methods=["POST"])
def record_purchase():
    product = request.form["product"]
    quantity = int(request.form["quantity"])
    payment = request.form["payment"]
    customer = request.form["customer"]
    
    # Auto-link Supplier
    supplier_id = None
    supplier = find_supplier_by_product_name(product)
    if supplier:
        supplier_id = supplier[0]  # ID is at index 0

    conn = get_db()
    cursor = conn.cursor()

    # Get price + stock
    cursor.execute("SELECT price, stock FROM products WHERE name = ?", (product,))
    row = cursor.fetchone()

    if not row:
        return "Product not found."

    price = row["price"]
    stock = row["stock"]

    if quantity > stock:
        return "Not enough stock!"

    total = price * quantity

    # Create date
    import datetime
    date = datetime.datetime.now().strftime("%Y-%m-%d")

    # Save transaction (EXACTLY MATCHES YOUR TABLE)
    model_add_transaction(product, quantity, total, date, customer, payment, supplier_id)


    # Save receipt for dashboard display
    session["receipt"] = {
        "product": product,
        "quantity": quantity,
        "payment": payment,
        "customer": customer,
        "total": total,
        "date": date,
        "supplier_id": supplier_id
    }

    # Reduce stock
    cursor.execute("""
        UPDATE products
        SET stock = stock - ?
        WHERE name = ?
    """, (quantity, product))

    conn.commit()

    return redirect(url_for("dashboard"))

# ============================
# SUPPLIERS PAGE
# ============================
@app.route("/suppliers")
def suppliers():
    suppliers = get_all_suppliers()
    return render_template("suppliers.html", suppliers=suppliers)


@app.route("/suppliers/add", methods=["POST"])
def add_supplier_route():
    name = request.form["name"]
    contact = request.form["contact"]
    phone = request.form["phone"]
    
    # Phone Validation
    if len(phone) != 11 or not phone.isdigit():
        flash("not valid number")
        return redirect("/suppliers")
    
    # Handle multiple products
    prod_names = request.form.getlist("prod_name[]")
    prod_stocks = request.form.getlist("prod_stock[]")
    prod_prices = request.form.getlist("prod_price[]")

    products_supplied_list = []

    # Add each product to inventory and build the supplied string
    for i in range(len(prod_names)):
        p_name = prod_names[i].strip()
        p_stock = prod_stocks[i]
        p_price = prod_prices[i]
        
        if p_name: # Only add if name is not empty
            # Add to Inventory
            # Note: add_product expects (name, stock, price)
            try:
                add_product(p_name, int(p_stock), float(p_price))
                products_supplied_list.append(p_name)
            except Exception as e:
                print(f"Error adding product {p_name}: {e}")
                # Potentially handle duplicates or errors gracefully

    products_supplied = ", ".join(products_supplied_list)

    try:
        add_supplier(name, contact, phone, products_supplied)
    except Exception as e:
        print(f"Error adding supplier: {e}")
        flash(f"Error: Could not add supplier. {e}")
        return redirect("/suppliers")
        
    return redirect("/suppliers")


@app.route("/suppliers/update/<int:id>", methods=["POST"])
def update_supplier_route(id):
    name = request.form["name"]
    contact = request.form["contact"]
    phone = request.form["phone"]

    # Phone Validation
    if len(phone) != 11 or not phone.isdigit():
        flash("not valid number")
        return redirect("/suppliers")
    products_supplied = request.form["products_supplied"]

    update_supplier(id, name, contact, phone, products_supplied)
    return redirect("/suppliers")


@app.post("/suppliers/delete/<int:id>")
def delete_supplier_route(id):
    model_delete_supplier(id)
    return redirect("/suppliers")


# ============================
# ANALYTICS PAGE
# ============================
@app.route("/analytics")
def analytics():
    from models.analytics import get_analytics_data
    data = get_analytics_data()
    return render_template("analytics.html", data=data)

@app.teardown_appcontext
def teardown_db(exception):
    close_db()

# ============================
# AUTH ROUTES
# ============================
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = authenticate_user(username, password)
        if user:
            session["user"] = user["username"]
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password"
    
    return render_template("login.html", error=error)

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if register_user(username, password):
            return redirect(url_for("login"))
        else:
            error = "Username already exists"
            
    return render_template("register.html", error=error)

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# ============================
# RUN APP
# ===============================
if __name__ == "__main__":
    app.run(debug=True)
