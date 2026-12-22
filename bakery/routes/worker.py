# страница работника
from fastapi import Form, Request

import db
from core import app, go_to, render

STATUSES = ["принят", "готовится", "готов", "выдан"]


# старый адрес, ведет на список заказов
@app.get("/worker")
def worker():
    return go_to("/orders")


# список заказов: в работе и выданные отдельно
@app.get("/orders")
def orders_page(request: Request):
    if not request.session.get("worker"):
        return go_to("/login/worker")

    active = []
    issued = []
    for order in db.get_all_orders():
        if order["status"] == "выдан":
            issued.append(order)
        else:
            active.append(order)
    data = {"active": active, "issued": issued, "statuses": STATUSES}
    return render(request, "orders.html", data)


# меняет статус заказа
@app.post("/orders")
def change_status(request: Request, order_id: int = Form(0), status: str = Form("")):
    if not request.session.get("worker"):
        return go_to("/login/worker")
    if status in STATUSES:
        db.change_status(order_id, status)
    return go_to("/orders")
