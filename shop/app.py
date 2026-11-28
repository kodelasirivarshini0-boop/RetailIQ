from flask import (
    Flask, render_template, redirect,
    url_for, session, request, flash
)

from database import (
    products_collection,
    orders_collection,
    users_collection
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from datetime import datetime, timezone
from uuid import uuid4
from recommendations import (
    get_recommended_products,
    get_personalized_products
)
app = Flask(__name__)
app.secret_key = "retailiq_shopping_secret"

# -----------------------------------
# USER REGISTRATION
# -----------------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([name, email, password, confirm_password]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("signup"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("signup"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("signup"))

        existing_user = users_collection.find_one({"email": email})

        if existing_user:
            flash("Email is already registered. Please log in.", "error")
            return redirect(url_for("signup"))

        user = {
            "name": name,
            "email": email,
            "password": generate_password_hash(password)
        }

        users_collection.insert_one(user)

        flash("Registration successful! Please log in.", "success")

        return redirect(url_for("login"))

    return render_template("signup.html")

# -----------------------------------
# USER LOGIN
# -----------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = users_collection.find_one({"email": email})

        if user and check_password_hash(user["password"], password):

            session["customer_email"] = user["email"]
            session["customer_name"] = user["name"]

            flash("Login successful!", "success")

            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")

# -----------------------------------
# USER LOGOUT
# -----------------------------------

@app.route("/logout")
def logout():

    session.pop("customer_email", None)
    session.pop("customer_name", None)

    flash("You have logged out successfully.", "success")

    return redirect(url_for("home"))
# Homepage
@app.route("/")
def home():

    products = list(
        products_collection.find({}, {"_id": 0})
    )

    cart = session.get("cart", {})

    if not isinstance(cart, dict):
        cart = {}
        session["cart"] = cart

    cart_count = sum(int(q) for q in cart.values())

    # Get personalized recommendations
    customer_email = session.get("customer_email")

    recommended_products = get_personalized_products(
        customer_email,
        top_n=4
    )

    return render_template(
        "index.html",
        products=products,
        cart_count=cart_count,
        recommended_products=recommended_products
    )

    # Get product recommendations
    recommended_products = get_recommended_products(top_n=4)

    return render_template(
        "index.html",
        products=products,
        cart_count=cart_count,
        recommended_products=recommended_products
    )


# Add product to cart
@app.route("/add-to-cart/<int:product_id>")
def add_to_cart(product_id):
    product = products_collection.find_one({"id": product_id})

    if not product:
        return redirect(url_for("home"))

    cart = session.get("cart", {})
    if not isinstance(cart, dict):
        cart = {}

    key = str(product_id)
    cart[key] = int(cart.get(key, 0)) + 1
    session["cart"] = cart

    return redirect(url_for("home"))


# Display shopping cart
@app.route("/cart")
def view_cart():
    cart = session.get("cart", {})
    if not isinstance(cart, dict):
        cart = {}

    cart_items = []
    total = 0
    cart_count = 0

    for product_id, quantity in cart.items():
        product = products_collection.find_one(
            {"id": int(product_id)},
            {"_id": 0}
        )

        if product:
            quantity = int(quantity)
            item_total = product["price"] * quantity

            cart_items.append({
                "product": product,
                "quantity": quantity,
                "item_total": item_total
            })

            total += item_total
            cart_count += quantity

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total,
        cart_count=cart_count
    )


# Remove product from cart
@app.route("/remove-from-cart/<int:product_id>")
def remove_from_cart(product_id):
    cart = session.get("cart", {})

    if isinstance(cart, dict):
        cart.pop(str(product_id), None)
        session["cart"] = cart

    return redirect(url_for("view_cart"))


# Clear cart
@app.route("/clear-cart")
def clear_cart():
    session["cart"] = {}
    return redirect(url_for("view_cart"))


# Checkout page
@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    cart = session.get("cart", {})

    if not isinstance(cart, dict) or not cart:
        return redirect(url_for("view_cart"))

    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = products_collection.find_one(
            {"id": int(product_id)},
            {"_id": 0}
        )

        if product:
            quantity = int(quantity)
            item_total = product["price"] * quantity

            cart_items.append({
                "product_id": product["id"],
                "stock_code": str(product["id"]),
                "description": product["name"],
                "category": product["category"],
                "quantity": quantity,
                "unit_price": product["price"],
                "total_price": item_total
            })

            total += item_total

    if not cart_items:
        return redirect(url_for("view_cart"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        country = request.form.get("country", "India").strip()

        if not all([name, email, phone, address, country]):
            return render_template(
                "checkout.html",
                cart_items=cart_items,
                total=total,
                error="Please fill in all the fields."
            )

        invoice_no = "INV-" + uuid4().hex[:10].upper()

        order = {
            "invoice_no": invoice_no,
            "customer_id": email,
            "customer_name": name,
            "email": email,
            "phone": phone,
            "address": address,
            "country": country,
            "invoice_date": datetime.now(timezone.utc),
            "items": cart_items,
            "total_amount": total,
            "status": "Placed"
        }

        orders_collection.insert_one(order)
        session["customer_email"] = email

        session["cart"] = {}

        return redirect(
            url_for("order_success", invoice_no=invoice_no)
        )

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        total=total
    )


# Order confirmation
@app.route("/order-success/<invoice_no>")
def order_success(invoice_no):

    order = orders_collection.find_one(
        {"invoice_no": invoice_no},
        {"_id": 0}
    )

    if not order:
        return redirect(url_for("home"))

    return render_template(
        "order_success.html",
        order=order
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
