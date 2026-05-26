# utils/validators.py
import re

def validate_email(email: str) -> bool:
    if not email:  # Email може бути необов'язковим, але якщо введено - перевіряємо
        return True
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None


def validate_phone(phone: str) -> bool:
    if not phone:
        return False

    # Дозволяємо користувачу вводити пробіли, дефіси та дужки, тимчасово їх видаляючи
    clean_phone = re.sub(r"[\s\-\(\)]", "", phone)

    # Сувора перевірка: тільки можливий '+' на початку і рівно від 10 до 12 цифр.
    # Будь-яка літера чи інший символ (наприклад, 'hh') поверне False!
    if not re.fullmatch(r"^\+?\d{10,12}$", clean_phone):
        return False

    return True

def is_not_empty(text: str) -> bool:
    return bool(text and text.strip())