# проверки данных из форм


# переводит текст в количество от 0 до 20, если не получилось то None
def read_quantity(text):
    text = text.strip()
    if text == "":
        return 0
    try:
        quantity = int(text)
    except ValueError:
        return None
    if quantity < 0 or quantity > 20:
        return None
    return quantity


# проверяет телефон: только цифры и символы + - ( ) пробел, цифр от 10 до 15
def check_phone(phone):
    digits = 0
    for symbol in phone:
        if symbol in "0123456789":
            digits = digits + 1
        elif symbol not in "+-() ":
            return False
    return digits == 11


# оставляет в телефоне только цифры, если телефон неверный то None
def clean_phone(text):
    if not check_phone(text):
        return None
    digits = ""
    for symbol in text:
        if symbol in "0123456789":
            digits = digits + symbol
    return digits


# переводит текст в цену больше 0, если не получилось то None
def read_price(text):
    text = text.strip().replace(",", ".")
    try:
        price = round(float(text), 2)
    except ValueError:
        return None
    # такое условие отсекает и nan, и inf
    if price > 0 and price <= 100000:
        return price
    return None
