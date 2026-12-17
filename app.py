import os
import random
import smtplib
import sqlite3
from datetime import datetime
from email.message import EmailMessage
from functools import wraps

from flask import Flask, jsonify, request, send_from_directory, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__, static_folder="public", static_url_path="")
app.secret_key = os.environ.get("SECRET_KEY", "partpulse-dev-secret-change-in-prod")

DB_PATH = os.environ.get("DB_PATH", "partpulse.db")
ADMIN_OWNER_CODE = os.environ.get("ADMIN_OWNER_CODE", "1234567891011121314151617181920")
AUTHENTICATOR_EMAIL = os.environ.get("AUTHENTICATOR_EMAIL", "ah3627082@gmail.com")

SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")

SEED_PRODUCTS = [
    ("PP-70-01", "Forged 70cc Piston & Ring Assembly", "Honda", "2-Wheeler", "70cc", "Engine", 2850, 34, "piston",
     "https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&w=600&q=80",
     "High-compression aluminum alloy piston kit engineered for 70cc commuter motorcycles.",
     "Converts combustion gas expansion into linear mechanical force transferred to the crankshaft."),
    ("PP-70-02", "70cc Heavy-Duty CDI Ignition Unit", "Denso", "2-Wheeler", "70cc", "Electrical", 1650, 48, "spark",
     "https://images.unsplash.com/photo-1581092160562-40aa08e78837?auto=format&fit=crop&w=600&q=80",
     "Capacitor Discharge Ignition module delivering crisp cold starts and stable RPM spark timing.",
     "Stores electrical charge and releases high-voltage pulses to the ignition coil."),
    ("PP-70-03", "70cc Slide Carburetor Assembly", "Honda", "2-Wheeler", "70cc", "Engine", 3400, 26, "piston",
     "https://images.unsplash.com/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=600&q=80",
     "Precision-tuned fuel carburetor built for optimal mileage on CD-70 bikes.",
     "Atomizes fuel and blends it with intake air in the ideal ratio before combustion."),
    ("PP-70-04", "70cc Heavy-Duty Chain & Sprocket Kit", "Atlas Honda", "2-Wheeler", "70cc", "Engine", 2200, 40, "piston",
     "https://images.unsplash.com/photo-1591637333184-19aa84b3e01f?auto=format&fit=crop&w=600&q=80",
     "Hardened carbon-steel 420 roller chain with front and rear sprockets.",
     "Transfers rotational torque efficiently from the transmission to the rear wheel."),
    ("PP-125-01", "125cc 5-Plate Wet Clutch Assembly", "Honda", "2-Wheeler", "125cc", "Engine", 4900, 22, "piston",
     "https://images.unsplash.com/photo-1486262715619-67b85e0b08d3?auto=format&fit=crop&w=600&q=80",
     "High-friction cork-composite clutch plates built for zero-slip power transfer in 125cc bikes.",
     "Engages and disengages engine torque from the gearbox smoothly."),
    ("PP-125-02", "125cc Hydraulic Front Disc Caliper & Rotor", "Yamaha", "2-Wheeler", "125cc", "Braking", 6400, 19, "brake",
     "https://images.unsplash.com/photo-1615906655593-ad0386982a0f?auto=format&fit=crop&w=600&q=80",
     "Drilled stainless steel 240mm rotor paired with a dual-piston hydraulic caliper.",
     "Converts hydraulic fluid pressure into clamping friction to stop the front wheel."),
    ("PP-125-03", "125cc Fuel Tank & Side Cowls", "Suzuki", "2-Wheeler", "125cc", "Body", 11200, 12, "body",
     "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?auto=format&fit=crop&w=600&q=80",
     "Reinforced steel fuel tank with scratch-resistant monochrome gloss coating.",
     "Houses fuel supply safely while channeling airflow around the engine."),
    ("PP-125-04", "125cc LED Projector Headlight & Indicator Set", "Honda", "2-Wheeler", "125cc", "Electrical", 4200, 30, "spark",
     "https://images.unsplash.com/photo-1558981403-c5f9899a28bc?auto=format&fit=crop&w=600&q=80",
     "High-lumen 12V LED headlight assembly with matching waterproof turn signals.",
     "Improves nighttime road visibility while drawing lower electrical load."),
    ("PP-125-05", "125cc Heavy-Duty Rear Shock Absorber Pair", "Suzuki", "2-Wheeler", "125cc", "Suspension", 5600, 18, "suspension",
     "https://images.unsplash.com/photo-1558980664-769d59546b3d?auto=format&fit=crop&w=600&q=80",
     "Adjustable coil-over hydraulic rear dampers for bumpy city roads.",
     "Absorbs vertical road shocks and dampens spring rebound."),
    ("PP-600-01", "600cc Brembo Dual Floating Rotors", "Brembo", "2-Wheeler", "600cc", "Braking", 48500, 7, "brake",
     "https://images.unsplash.com/photo-1609630875171-b1321377ee65?auto=format&fit=crop&w=600&q=80",
     "320mm full-floating high-carbon steel brake discs for 600cc superbikes.",
     "Allows thermal expansion without warping under extreme track braking."),
    ("PP-600-02", "600cc Iridium IX Laser Spark Plug Set (4x)", "NGK", "2-Wheeler", "600cc", "Electrical", 9800, 25, "spark",
     "https://images.unsplash.com/photo-1597766353939-ebdbe7f3f952?auto=format&fit=crop&w=600&q=80",
     "Ultra-fine 0.6mm laser-welded iridium electrodes for 16,000 RPM engines.",
     "Ignites compressed air-fuel mixture reliably at extreme engine speeds."),
    ("PP-600-03", "600cc Carbon-Weave Front Fairing", "Yamaha", "2-Wheeler", "600cc", "Body", 36000, 5, "body",
     "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?auto=format&fit=crop&w=600&q=80",
     "Lightweight composite nose cowl engineered for high-speed downforce.",
     "Reduces aerodynamic drag and directs cool air into the ram-air intake."),
    ("PP-1300-01", "1300cc-1800cc VVT-i Timing Chain Kit", "Toyota", "4-Wheeler", "1300cc+", "Engine", 24500, 14, "piston",
     "https://images.unsplash.com/photo-1487754180451-c456f719a1fc?auto=format&fit=crop&w=600&q=80",
     "OEM steel timing chain, hydraulic tensioner, and low-friction guide rails.",
     "Synchronizes crankshaft and camshaft rotation accurately."),
    ("PP-1300-02", "4-Wheeler Ceramic Ventilated Brake Set", "Bosch", "4-Wheeler", "1300cc+", "Braking", 16800, 28, "brake",
     "https://images.unsplash.com/photo-1615906655593-ad0386982a0f?auto=format&fit=crop&w=600&q=80",
     "Low-dust ceramic brake pads with internally vented cast-iron rotors.",
     "Dissipates braking heat while providing silent, consistent stopping power."),
    ("PP-1300-03", "Twin-Tube MacPherson Strut Assembly", "KYB", "4-Wheeler", "1300cc+", "Suspension", 29400, 11, "suspension",
     "https://images.unsplash.com/photo-1580274455191-1c62238fa333?auto=format&fit=crop&w=600&q=80",
     "Nitrogen-pressurized shock absorber and coil spring assembly.",
     "Dampens suspension oscillations and maintains continuous tire contact."),
    ("PP-1300-04", "High-Output 110A Alternator", "Denso", "4-Wheeler", "1300cc+", "Electrical", 21500, 9, "spark",
     "https://images.unsplash.com/photo-1581092160562-40aa08e78837?auto=format&fit=crop&w=600&q=80",
     "Brushless-grade copper stator alternator for modern 1300cc+ cars.",
     "Converts belt drive rotation into regulated 14.2V DC electrical power."),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'member',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                brand TEXT NOT NULL,
                vehicle TEXT NOT NULL,
                cc TEXT NOT NULL,
                category TEXT NOT NULL,
                price INTEGER NOT NULL,
                stock INTEGER NOT NULL,
                icon TEXT DEFAULT 'piston',
                image TEXT DEFAULT '',
                desc TEXT NOT NULL,
                func TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                user_email TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                total INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending Verification',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                qty INTEGER NOT NULL,
                price INTEGER NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            );

            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                recipient TEXT NOT NULL,
                summary TEXT NOT NULL,
                delivery TEXT NOT NULL,
                unread INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );
            """
        )
        count = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            db.executemany(
                """
                INSERT INTO products (id, name, brand, vehicle, cc, category, price, stock, icon, image, desc, func)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                SEED_PRODUCTS,
            )


def send_checkout_email(order_id, customer_name, phone, items_summary, total, payment_method, address):
    if not (SMTP_USER and SMTP_PASS):
        return False
    try:
        msg = EmailMessage()
        msg["Subject"] = f"New PartPulse Order: {order_id} (PKR {total:,})"
        msg["From"] = SMTP_USER
        msg["To"] = AUTHENTICATOR_EMAIL
        msg.set_content(
            f"New checkout received on Online PartPulse System:\n\n"
            f"Order ID: {order_id}\n"
            f"Customer: {customer_name}\n"
            f"Phone: {phone}\n"
            f"Items: {items_summary}\n"
            f"Total: PKR {total:,}\n"
            f"Payment: {payment_method}\n"
            f"Delivery: {address}\n"
        )
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        return True
    except Exception:
        return False


def require_member(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return jsonify({"error": "Authentication required. Please sign in."}), 401
        return fn(*args, **kwargs)
    return wrapper


def require_admin(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            return jsonify({"error": "Admin authorization required."}), 403
        return fn(*args, **kwargs)
    return wrapper


@app.route("/")
def serve_index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/products", methods=["GET"])
def list_products():
    with get_db() as db:
        rows = db.execute("SELECT * FROM products ORDER BY rowid DESC").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/auth/me", methods=["GET"])
def get_me():
    return jsonify({"user": session.get("user"), "is_admin": bool(session.get("is_admin"))})


@app.route("/api/auth/signup", methods=["POST"])
def signup():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""
    if not name or not email or len(password) < 6:
        return jsonify({"error": "Valid name, email, and password (6+ chars) are required."}), 400
    try:
        with get_db() as db:
            db.execute(
                "INSERT INTO users (name, email, phone, password_hash, role, created_at) VALUES (?, ?, ?, ?, 'member', ?)",
                (name, email, phone, generate_password_hash(password), datetime.now().strftime("%Y-%m-%d %H:%M")),
            )
    except sqlite3.IntegrityError:
        return jsonify({"error": "An account with this email already exists."}), 409

    user = {"name": name, "email": email, "phone": phone, "role": "member"}
    session["user"] = user
    return jsonify({"user": user}), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(force=True)
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    with get_db() as db:
        row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if not row or not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401
    user = {"name": row["name"], "email": row["email"], "phone": row["phone"], "role": row["role"]}
    session["user"] = user
    return jsonify({"user": user})


@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"ok": True})


@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json(force=True)
    code = (data.get("code") or "").strip()
    if code != ADMIN_OWNER_CODE:
        return jsonify({"error": "Invalid owner authenticator code."}), 403
    session["is_admin"] = True
    return jsonify({"ok": True, "email": AUTHENTICATOR_EMAIL})


@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("is_admin", None)
    return jsonify({"ok": True})


@app.route("/api/orders", methods=["POST"])
@require_member
def create_order():
    data = request.get_json(force=True)
    cart_items = data.get("items") or []
    customer_name = (data.get("customerName") or session["user"]["name"]).strip()
    phone = (data.get("phone") or "").strip()
    address = (data.get("address") or "").strip()
    payment_method = (data.get("paymentMethod") or "Cash on Delivery").strip()

    if not cart_items or not phone or not address:
        return jsonify({"error": "Cart items, phone, and delivery address are required."}), 400

    order_id = f"ORD-{random.randint(100000, 999999)}"
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    resolved_items = []
    total = 0

    with get_db() as db:
        for item in cart_items:
            pid = item.get("id")
            qty = int(item.get("qty", 1))
            if qty <= 0:
                continue
            prod = db.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
            if not prod or prod["stock"] < qty:
                return jsonify({"error": f"Insufficient stock for {pid}."}), 400
            db.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (qty, pid))
            total += prod["price"] * qty
            resolved_items.append((order_id, pid, prod["name"], qty, prod["price"]))

        if not resolved_items:
            return jsonify({"error": "No valid items in order."}), 400

        db.execute(
            """
            INSERT INTO orders (order_id, user_email, customer_name, phone, address, payment_method, total, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending Verification', ?)
            """,
            (order_id, session["user"]["email"], customer_name, phone, address, payment_method, total, created_at),
        )
        db.executemany(
            "INSERT INTO order_items (order_id, product_id, product_name, qty, price) VALUES (?, ?, ?, ?, ?)",
            resolved_items,
        )

        items_summary = ", ".join(f"{name} (x{qty})" for _, _, name, qty, _ in resolved_items)
        db.execute(
            "INSERT INTO notifications (order_id, recipient, summary, delivery, unread, created_at) VALUES (?, ?, ?, ?, 1, ?)",
            (order_id, AUTHENTICATOR_EMAIL, f"{customer_name} ({phone}) ordered: {items_summary} — PKR {total:,}", f"{payment_method} | {address}", created_at),
        )

    email_sent = send_checkout_email(order_id, customer_name, phone, items_summary, total, payment_method, address)
    return jsonify({"orderId": order_id, "total": total, "emailSent": email_sent, "authenticatorEmail": AUTHENTICATOR_EMAIL}), 201


@app.route("/api/orders/mine", methods=["GET"])
@require_member
def my_orders():
    with get_db() as db:
        orders = db.execute("SELECT * FROM orders WHERE user_email = ? ORDER BY rowid DESC", (session["user"]["email"],)).fetchall()
        result = []
        for o in orders:
            items = db.execute("SELECT product_id, product_name, qty, price FROM order_items WHERE order_id = ?", (o["order_id"],)).fetchall()
            d = dict(o)
            d["items"] = [dict(i) for i in items]
            result.append(d)
    return jsonify(result)


@app.route("/api/admin/orders", methods=["GET"])
@require_admin
def admin_orders():
    with get_db() as db:
        orders = db.execute("SELECT * FROM orders ORDER BY rowid DESC").fetchall()
        result = []
        for o in orders:
            items = db.execute("SELECT product_id, product_name, qty, price FROM order_items WHERE order_id = ?", (o["order_id"],)).fetchall()
            d = dict(o)
            d["items"] = [dict(i) for i in items]
            result.append(d)
    return jsonify(result)


@app.route("/api/admin/orders/<order_id>/status", methods=["PATCH"])
@require_admin
def admin_update_order_status(order_id):
    status = (request.get_json(force=True).get("status") or "").strip()
    if not status:
        return jsonify({"error": "Status is required."}), 400
    with get_db() as db:
        db.execute("UPDATE orders SET status = ? WHERE order_id = ?", (status, order_id))
    return jsonify({"ok": True})


@app.route("/api/admin/products", methods=["POST"])
@require_admin
def admin_add_product():
    d = request.get_json(force=True)
    pid = f"PP-{random.randint(1000, 9999)}"
    with get_db() as db:
        db.execute(
            """
            INSERT INTO products (id, name, brand, vehicle, cc, category, price, stock, icon, image, desc, func)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (pid, d["name"], d["brand"], d["vehicle"], d["cc"], d["category"], int(d["price"]), int(d["stock"]),
             d.get("icon", "piston"), d.get("image", ""), d["desc"], d["func"]),
        )
    return jsonify({"id": pid}), 201


@app.route("/api/admin/products/<product_id>/price", methods=["PATCH"])
@require_admin
def admin_update_price(product_id):
    price = int(request.get_json(force=True).get("price", 0))
    if price <= 0:
        return jsonify({"error": "Price must be a positive number."}), 400
    with get_db() as db:
        db.execute("UPDATE products SET price = ? WHERE id = ?", (price, product_id))
    return jsonify({"ok": True, "price": price})


@app.route("/api/admin/products/<product_id>", methods=["DELETE"])
@require_admin
def admin_delete_product(product_id):
    with get_db() as db:
        db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    return jsonify({"ok": True})


@app.route("/api/admin/notifications", methods=["GET"])
@require_admin
def admin_notifications():
    with get_db() as db:
        rows = db.execute("SELECT * FROM notifications ORDER BY id DESC").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/admin/notifications/read", methods=["POST"])
@require_admin
def admin_mark_notifications_read():
    with get_db() as db:
        db.execute("UPDATE notifications SET unread = 0")
    return jsonify({"ok": True})


init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
