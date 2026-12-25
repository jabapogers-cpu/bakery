# работа с базой данных
import json
import os
import sqlite3
from datetime import datetime

FOLDER = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(FOLDER, "bakery.db")
SEED_PATH = os.path.join(FOLDER, "seed.json")


# открывает соединение с базой
def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# выполняет запрос и возвращает все найденные строки
def select(sql, params=()):
    connection = connect()
    rows = connection.execute(sql, params).fetchall()
    connection.close()
    return rows


# выполняет запрос, который меняет данные
def execute(sql, params=()):
    connection = connect()
    connection.execute(sql, params)
    connection.commit()
    connection.close()


# создает таблицы и добавляет товары из seed.json
def init_db():
    connection = connect()
    connection.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT NOT NULL,
        price REAL NOT NULL,
        is_active INTEGER NOT NULL DEFAULT 1)""")
    connection.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_name TEXT NOT NULL,
        phone TEXT NOT NULL,
        status TEXT NOT NULL,
        created_at TEXT NOT NULL)""")
    connection.execute("""CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        price REAL NOT NULL)""")
    connection.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL)""")

    names = []
    for column in connection.execute("PRAGMA table_info(orders)").fetchall():
        names.append(column["name"])
    if "user_id" not in names:
        connection.execute("ALTER TABLE orders ADD COLUMN user_id INTEGER")

    count = connection.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        file = open(SEED_PATH, encoding="utf-8")
        products = json.load(file)
        file.close()
        for product in products:
            connection.execute(
                "INSERT INTO products (name, description, price) VALUES (?, ?, ?)",
                (product["name"], product["description"], product["price"]))
    connection.commit()
    connection.close()

# список всех активных товаров
def get_active_products():
    return select("SELECT * FROM products WHERE is_active = ? ORDER BY id", (1,))

# Возвращает один активный товар
def get_product(product_id):
    rows = select("SELECT * FROM products WHERE id = ? AND is_active = ?", (product_id, 1))
    if len(rows) == 0:
        return None
    return rows[0]


# добавляет новый товар
def add_product(name, description, price):
    execute("INSERT INTO products (name, description, price) VALUES (?, ?, ?)",
            (name, description, price))


# меняет название, описание и цену товара
def update_product(product_id, name, description, price):
    execute("UPDATE products SET name = ?, description = ?, price = ? WHERE id = ?",
            (name, description, price, product_id))


# прячет товар с сайта, но строка остается для старых заказов
def delete_product(product_id):
    execute("UPDATE products SET is_active = ? WHERE id = ?", (0, product_id))


# создает заказ с составом и возвращает его номер
def create_order(user_id, client_name, phone, items):
    connection = connect()
    created_at = datetime.now().strftime("%d.%m.%Y %H:%M")
    cursor = connection.execute(
        "INSERT INTO orders (user_id, client_name, phone, status, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, client_name, phone, "принят", created_at))
    order_id = cursor.lastrowid
    for item in items:
        connection.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
            (order_id, item["product_id"], item["quantity"], item["price"]))
    # заказ и его состав сохраняются вместе
    connection.commit()
    connection.close()
    return order_id


# собирает заказ для шаблона: данные, состав и сумма
def make_order(row):
    goods = select("""SELECT products.name, order_items.quantity, order_items.price
        FROM order_items
        JOIN products ON products.id = order_items.product_id
        WHERE order_items.order_id = ?""", (row["id"],))
    total = 0
    for item in goods:
        total = total + item["price"] * item["quantity"]

    order = {}
    order["id"] = row["id"]
    order["user_id"] = row["user_id"]
    order["client_name"] = row["client_name"]
    order["phone"] = row["phone"]
    order["status"] = row["status"]
    order["created_at"] = row["created_at"]
    order["goods"] = goods
    order["total"] = total
    return order


# возвращает один заказ по номеру или None
def get_order(order_id):
    rows = select("SELECT * FROM orders WHERE id = ?", (order_id,))
    if len(rows) == 0:
        return None
    return make_order(rows[0])


# возвращает все заказы, новые сверху
def get_all_orders():
    orders = []
    for row in select("SELECT * FROM orders ORDER BY id DESC"):
        orders.append(make_order(row))
    return orders


# ставит заказу новый статус
def change_status(order_id, new_status):
    execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))


# добавляет пользователя и возвращает его id
def create_user(name, phone, password):
    connection = connect()
    cursor = connection.execute(
        "INSERT INTO users (name, phone, password) VALUES (?, ?, ?)",
        (name, phone, password))
    connection.commit()
    user_id = cursor.lastrowid
    connection.close()
    return user_id


# ищет пользователя по id, если нет то None
def get_user(user_id):
    rows = select("SELECT * FROM users WHERE id = ?", (user_id,))
    if len(rows) == 0:
        return None
    return rows[0]


# ищет пользователя по телефону, если нет то None
def get_user_by_phone(phone):
    rows = select("SELECT * FROM users WHERE phone = ?", (phone,))
    if len(rows) == 0:
        return None
    return rows[0]


# меняет имя и телефон пользователя
def update_user(user_id, name, phone):
    execute("UPDATE users SET name = ?, phone = ? WHERE id = ?", (name, phone, user_id))


# возвращает заказы одного пользователя, новые сверху
def get_user_orders(user_id):
    orders = []
    for row in select("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (user_id,)):
        orders.append(make_order(row))
    return orders
