from fastapi.testclient import TestClient

import core
from app import app

PHONE = "+7 999 123-45-67"
# в seed.json товар с id 3 это багет
ORDER = {"product_id": ["3"], "quantity": ["2"], "action": "order"}


# регистрирует покупателя, нужна другим тестам
def register(client, phone=PHONE, password="secret1"):
    data = {"name": "Иван", "phone": phone, "password": password}
    return client.post("/register", data=data)


# несуществующая страница дает красивую 404
def test_404_page(client):
    answer = client.get("/net-takoy")
    assert answer.status_code == 404
    assert "Страница не найдена" in answer.text


# неверный номер заказа в адресе
def test_bad_order_id(client):
    answer = client.get("/order/abc")
    assert answer.status_code == 422
    assert "Некорректный запрос" in answer.text


# на главной есть товары из seed.json
def test_index_has_products(client):
    answer = client.get("/")
    assert answer.status_code == 200
    assert "Багет" in answer.text


# гость при заказе попадает на страницу входа
def test_guest_goes_to_login(client):
    answer = client.post("/", data=ORDER, follow_redirects=False)
    assert answer.status_code == 303
    assert answer.headers["location"] == "/login"


# корзина гостя остается после регистрации
def test_cart_kept_after_register(client):
    client.post("/", data=ORDER)
    register(client)
    assert "Багет x 2" in client.get("/").text


# после регистрации можно оформить заказ
def test_register_and_order(client):
    register(client)
    answer = client.post("/", data=ORDER, follow_redirects=False)
    assert answer.headers["location"] == "/order/1"
    page = client.get("/order/1")
    assert page.status_code == 200
    assert "принят" in page.text
    assert "Багет" in page.text


# пустой заказ нельзя оформить
def test_empty_order(client):
    register(client)
    data = {"product_id": ["3"], "quantity": ["0"], "action": "order"}
    assert "Выберите хотя бы один товар" in client.post("/", data=data).text


# количество больше 20 нельзя
def test_quantity_too_big(client):
    register(client)
    data = {"product_id": ["3"], "quantity": ["21"], "action": "order"}
    assert "от 0 до 20" in client.post("/", data=data).text


# неверный телефон при регистрации
def test_register_bad_phone(client):
    answer = register(client, phone="abc")
    assert "номер телефона" in answer.text


# один телефон нельзя зарегистрировать дважды
def test_register_same_phone_twice(client):
    register(client)
    assert "уже зарегистрирован" in register(client).text


# вход с неверным паролем
def test_login_wrong_password(client):
    register(client)
    other = TestClient(app)
    data = {"phone": PHONE, "password": "wrong"}
    assert "Неверный телефон или пароль" in other.post("/login", data=data).text


# без входа кабинет не открывается
def test_profile_needs_login(client):
    answer = client.get("/profile", follow_redirects=False)
    assert answer.status_code == 303
    assert answer.headers["location"] == "/login"


# смена имени в кабинете
def test_profile_update(client):
    register(client)
    answer = client.post("/profile", data={"name": "Петр", "phone": PHONE})
    assert "Данные сохранены" in answer.text
    assert "Петр" in answer.text


# чужой заказ открыть нельзя
def test_other_user_cannot_open_order(client):
    register(client)
    client.post("/", data=ORDER)
    other = TestClient(app)
    register(other, phone="+7 999 765-43-21")
    assert other.get("/order/1").status_code == 404


# цена товара должна быть больше нуля
def test_admin_price_must_be_positive(client):
    client.post("/login/admin", data={"password": "112233"})
    data = {"name": "Тест", "description": "Описание", "price": "0"}
    assert "больше 0" in client.post("/admin", data=data).text


# без ключа карта не показывается и /map отдает 404
def test_map_hidden_without_key(client):
    core.SETTINGS["YANDEX_MAPS_API_KEY"] = ""
    assert "/map" not in client.get("/").text
    assert client.get("/map").status_code == 404
