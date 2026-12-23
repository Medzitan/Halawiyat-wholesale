import sqlite3
import hashlib

DB = "halawiyat.db"


def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        shop TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        items TEXT NOT NULL,
        total REAL NOT NULL,
        status TEXT DEFAULT 'جديد',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )""")
    conn.commit()
    conn.close()


def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


def register(name, shop, phone, password):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO users (name, shop, phone, password) VALUES (?,?,?,?)",
            (name, shop, phone, hash_pw(password)),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def login(phone, password):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT id, name, shop, phone FROM users WHERE phone=? AND password=?",
        (phone, hash_pw(password)),
    )
    row = c.fetchone()
    conn.close()
    return row


def save_order(user_id, items, total):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "INSERT INTO orders (user_id, items, total) VALUES (?,?,?)",
        (user_id, items, total),
    )
    order_id = c.lastrowid
    conn.commit()
    conn.close()
    return order_id


def get_user_orders(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT id, items, total, status, created_at FROM orders "
        "WHERE user_id=? ORDER BY id DESC",
        (user_id,),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def get_all_orders():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT o.id, o.items, o.total, o.status, o.created_at, "
        "u.name, u.shop, u.phone "
        "FROM orders o JOIN users u ON o.user_id = u.id "
        "ORDER BY o.id DESC"
    )
    rows = c.fetchall()
    conn.close()
    return rows


def mark_delivered(order_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE orders SET status='تم التوصيل' WHERE id=?", (order_id,))
    conn.commit()
    conn.close()
