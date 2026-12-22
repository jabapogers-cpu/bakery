from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from core import app, render

MESSAGES = {
    404: ("Страница не найдена", "Такой страницы нет. Проверьте адрес или вернитесь в меню."),
    403: ("Доступ закрыт", "У вас нет прав на эту страницу."),
    405: ("Действие не разрешено", "Так открыть эту страницу нельзя."),
    422: ("Некорректный запрос", "Проверьте адрес или данные формы."),
    500: ("Ошибка на сервере", "Что-то сломалось, попробуйте позже."),
}


# показывает страницу ошибки с нужным кодом
def show_error(request, code):
    title = "Ошибка"
    text = "Что-то пошло не так."
    if code in MESSAGES:
        title = MESSAGES[code][0]
        text = MESSAGES[code][1]
    data = {"code": code, "title": title, "text": text}
    return render(request, "error.html", data, code)


# ошибки вроде 404, когда страницы нет
@app.exception_handler(StarletteHTTPException)
def http_error(request, error):
    return show_error(request, error.status_code)


# неверные данные в адресе, например /order/abc
@app.exception_handler(RequestValidationError)
def validation_error(request, error):
    return show_error(request, 422)


# любая другая ошибка в коде
@app.exception_handler(Exception)
def server_error(request, error):
    return show_error(request, 500)
