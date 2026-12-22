# админка: товары и все заказы
from fastapi import Form, HTTPException, Request

import checks
import db
from core import app, go_to, render


# ищет ошибки в данных товара
def find_product_errors(name, description, price_text):
    errors = []
    if name.strip() == "" or description.strip() == "":
        errors.append("Заполните название и описание")
    if checks.read_price(price_text) is None:
        errors.append("Цена: число больше 0 и не больше 100000")
    return errors


# показывает админку: товары, форму и заказы
def show_admin(request: Request, errors, form):
    data = {"products": db.get_active_products(), "orders": db.get_all_orders(),
            "errors": errors, "form": form}
    return render(request, "admin.html", data)


# главная страница админки
@app.get("/admin")
def admin_page(request: Request):
    if not request.session.get("admin"):
        return go_to("/login/admin")
    return show_admin(request, [], {})


# добавляет товар
@app.post("/admin")
def add_product(request: Request, name: str = Form(""),
                description: str = Form(""), price: str = Form("")):
    if not request.session.get("admin"):
        return go_to("/login/admin")
    errors = find_product_errors(name, description, price)
    if len(errors) > 0:
        form = {"name": name, "description": description, "price": price}
        return show_admin(request, errors, form)
    db.add_product(name.strip(), description.strip(), checks.read_price(price))
    return go_to("/admin")


# форма изменения товара
@app.get("/admin/edit/{product_id}")
def edit_page(request: Request, product_id: int):
    if not request.session.get("admin"):
        return go_to("/login/admin")
    product = db.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404)
    return render(request, "product_form.html", {"form": product})


# сохраняет изменения товара
@app.post("/admin/edit/{product_id}")
def edit_product(request: Request, product_id: int, name: str = Form(""),
                 description: str = Form(""), price: str = Form("")):
    if not request.session.get("admin"):
        return go_to("/login/admin")
    errors = find_product_errors(name, description, price)
    if len(errors) > 0:
        form = {"name": name, "description": description, "price": price}
        return render(request, "product_form.html", {"form": form, "errors": errors})
    db.update_product(product_id, name.strip(), description.strip(), checks.read_price(price))
    return go_to("/admin")


# удаляет товар с сайта
@app.post("/admin/delete/{product_id}")
def delete_product(request: Request, product_id: int):
    if not request.session.get("admin"):
        return go_to("/login/admin")
    db.delete_product(product_id)
    return go_to("/admin")
