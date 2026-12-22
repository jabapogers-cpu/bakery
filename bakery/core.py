# общие вещи: приложение, шаблоны, настройки
import os
import secrets

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

import db


# читает пароли из файла .env и возвращает словарь
def read_env():
    settings = {}
    file = open(os.path.join(db.FOLDER, ".env"), encoding="utf-8")
    for line in file:
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            parts = line.split("=", 1)
            settings[parts[0].strip()] = parts[1].strip()
    file.close()
    return settings


SETTINGS = read_env()

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=secrets.token_hex(32))
templates = Jinja2Templates(directory=os.path.join(db.FOLDER, "templates"))


# возвращает вошедшего покупателя или None
def get_user(request: Request):
    # на странице ошибки 500 сессии может не быть
    if "session" not in request.scope:
        return None
    if "user_id" not in request.session:
        return None
    return db.get_user(request.session["user_id"])


# показывает шаблон, добавляя в него пользователя и признак работника
def render(request: Request, name, data, status=200):
    session = {}
    if "session" in request.scope:
        session = request.scope["session"]
    data["user"] = get_user(request)
    data["is_staff"] = session.get("worker") or session.get("admin")
    return templates.TemplateResponse(request, name, data, status_code=status)


# перенаправляет на другую страницу
def go_to(url):
    return RedirectResponse(url, status_code=303)
