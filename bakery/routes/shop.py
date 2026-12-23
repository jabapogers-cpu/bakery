# главная и страница заказа
from fastapi import Form, HTTPException, Request

import checks
import db
from core import SETTINGS, app, get_user, go_to, render


# собирает список выбранных товаров из словаря "id: количество"
def make_items(quantities):
    items = []
    for product in db.get_active_products():
        text = ""
        key = str(product["id"])
        if key in quantities:
            text = str(quantities[key])
        count = checks.read_quantity(text)
        if count is not None and count > 0:
            # цену берем из базы, а не из формы
            item = {"product_id": product["id"], "name": product["name"],
                    "price": product["price"], "quantity": count}
            items.append(item)
    return items


# считает сумму выбранных товаров
def count_total(items):
    total = 0
    for item in items:
        total = total + item["price"] * item["quantity"]
    return total


# ищет ошибки в количестве товаров
def find_quantity_errors(quantities):
    errors = []
    for product in db.get_active_products():
        text = ""
        key = str(product["id"])
        if key in quantities:
            text = str(quantities[key])
        if checks.read_quantity(text) is None:
            errors.append(product["name"] + ": количество от 0 до 20, только целое число")
    return errors


# показывает главную страницу с корзиной
def show_index(request: Request, quantities, errors):
    items = make_items(quantities)
    show_map = True
    data = {"products": db.get_active_products(), "errors": errors,
            "quantities": quantities, "items": items, "total": count_total(items),
            "show_map": show_map}
    return render(request, "index.html", data)


# главная страница, корзина берется из session
@app.get("/")
def index(request: Request):
    quantities = {}
    if "cart" in request.session:
        quantities = request.session["cart"]
    return show_index(request, quantities, [])


# кнопки "Заказать" и "Обновить корзину"
@app.post("/")
def post_index(request: Request,
               product_id: list[str] = Form([]),
               quantity: list[str] = Form([]),
               action: str = Form("order")):
    quantities = {}
    for i in range(len(product_id)):
        if i < len(quantity):
            quantities[product_id[i]] = quantity[i]

    errors = find_quantity_errors(quantities)
    items = make_items(quantities)

    # запоминаем корзину, чтобы она не пропала при входе
    cart = {}
    for item in items:
        cart[str(item["product_id"])] = item["quantity"]
    request.session["cart"] = cart

    if action == "cart" or len(errors) > 0:
        return show_index(request, quantities, errors)
    if len(items) == 0:
        return show_index(request, quantities, ["Выберите хотя бы один товар"])

    user = get_user(request)
    if user is None:
        return go_to("/login")

    order_id = db.create_order(user["id"], user["name"], user["phone"], items)
    request.session["cart"] = {}
    return go_to("/order/" + str(order_id))


# страница ожидания заказа
@app.get("/order/{order_id}")
def order_page(request: Request, order_id: int):
    user = get_user(request)
    is_staff = request.session.get("worker") or request.session.get("admin")
    if user is None and not is_staff:
        return go_to("/login")

    order = db.get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404)
    if not is_staff and order["user_id"] != user["id"]:
        raise HTTPException(status_code=404)
    return render(request, "order.html", {"order": order})
