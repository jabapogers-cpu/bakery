# регистрация, вход и личный кабинет покупателя
from fastapi import Form, Request

import checks
import db
from core import app, get_user, go_to, render


# показывает форму регистрации
@app.get("/register")
def register_page(request: Request):
    return render(request, "register.html", {"form": {}})


# создает нового пользователя
@app.post("/register")
def register(request: Request, name: str = Form(""), phone: str = Form(""),
             password: str = Form("")):
    name = name.strip()
    clean = checks.clean_phone(phone.strip())
    errors = []
    if name == "" or len(name) > 50:
        errors.append("Укажите имя (до 50 символов)")
    if clean is None:
        errors.append("Укажите номер телефона (от 10 до 15 цифр)")
    elif db.get_user_by_phone(clean) is not None:
        errors.append("Этот номер уже зарегистрирован")
    if len(password) < 6:
        errors.append("Пароль не короче 6 символов")

    if len(errors) > 0:
        form = {"name": name, "phone": phone}
        return render(request, "register.html", {"errors": errors, "form": form})

    user_id = db.create_user(name, clean, password)
    request.session["user_id"] = user_id
    return go_to("/")


# показывает форму входа
@app.get("/login")
def user_login_page(request: Request):
    info = None
    if "cart" in request.session and len(request.session["cart"]) > 0:
        info = "Чтобы оформить заказ, войдите или зарегистрируйтесь. Корзина сохранена."
    return render(request, "user_login.html", {"info": info})


# проверяет телефон и пароль
@app.post("/login")
def user_login(request: Request, phone: str = Form(""), password: str = Form("")):
    clean = checks.clean_phone(phone.strip())
    user = None
    if clean is not None:
        user = db.get_user_by_phone(clean)
    if user is None or user["password"] != password:
        return render(request, "user_login.html", {"errors": ["Неверный телефон или пароль"]})
    request.session["user_id"] = user["id"]
    return go_to("/")


# показывает личный кабинет: данные и заказы
def show_profile(request: Request, user, errors, info):
    data = {"form": user, "orders": db.get_user_orders(user["id"]),
            "errors": errors, "info": info}
    return render(request, "profile.html", data)


# страница личного кабинета
@app.get("/profile")
def profile_page(request: Request):
    user = get_user(request)
    if user is None:
        return go_to("/login")
    return show_profile(request, user, [], None)


# сохраняет новые имя и телефон
@app.post("/profile")
def save_profile(request: Request, name: str = Form(""), phone: str = Form("")):
    user = get_user(request)
    if user is None:
        return go_to("/login")

    name = name.strip()
    clean = checks.clean_phone(phone.strip())
    errors = []
    if name == "" or len(name) > 50:
        errors.append("Укажите имя (до 50 символов)")
    if clean is None:
        errors.append("Укажите номер телефона (от 10 до 15 цифр)")
    else:
        other = db.get_user_by_phone(clean)
        if other is not None and other["id"] != user["id"]:
            errors.append("Этот номер уже занят")

    if len(errors) > 0:
        return show_profile(request, user, errors, None)
    db.update_user(user["id"], name, clean)
    return show_profile(request, db.get_user(user["id"]), [], "Данные сохранены")
