# вход работника и админа, выход
from fastapi import Form, HTTPException, Request

from core import SETTINGS, app, go_to, render


# форма входа для работника или админа
@app.get("/login/{role}")
def login_page(request: Request, role: str):
    if role != "worker" and role != "admin":
        raise HTTPException(status_code=404)
    return render(request, "login.html", {"role": role})


# проверяет пароль из файла .env
@app.post("/login/{role}")
def login(request: Request, role: str, password: str = Form("")):
    if role != "worker" and role != "admin":
        raise HTTPException(status_code=404)
    if password == SETTINGS.get(role.upper() + "_PASSWORD"):
        request.session[role] = True
        if role == "worker":
            return go_to("/orders")
        return go_to("/admin")
    return render(request, "login.html", {"role": role, "errors": ["Неверный пароль"]})


# выход, очищает всю session
@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return go_to("/")
