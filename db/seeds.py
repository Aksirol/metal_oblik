# db/seeds.py
import hashlib
from db.manager import DBManager

def get_hash(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

def seed_initial_data():
    with DBManager() as cursor:
        # Перевірка, чи БД вже наповнена
        cursor.execute("SELECT COUNT(*) FROM СТАТУС")
        if cursor.fetchone()[0] > 0:
            return  # Дані вже існують

        # Наповнення таблиці СТАТУС (4 статуси)
        statuses = [("Нове",), ("В роботі",), ("Виконано",), ("Скасовано",)]
        cursor.executemany("INSERT INTO СТАТУС (назва) VALUES (?)", statuses)

        # Наповнення таблиці ТИП_КОНСТРУКЦІЇ (5 типів)
        construction_types = [
            ("Ферма", "Кроквяна ферма даху", 150.00),
            ("Колона", "Опорна несуча колона", 120.00),
            ("Балка", "Двотаврова перекривна балка", 130.00),
            ("Зв'язок", "Діагональний зв'язок жорсткості", 110.00),
            ("Сходи", "Маршові металеві сходи", 180.00)
        ]
        cursor.executemany(
            "INSERT INTO ТИП_КОНСТРУКЦІЇ (назва, опис, ціна_за_кг) VALUES (?, ?, ?)",
            construction_types
        )

        # Наповнення таблиці МАТЕРІАЛ (3 матеріали)
        materials = [
            ("Сталь 3ПС (Лист 10мм)", 45.50, 1500.00),
            ("Кутник 50х50х5", 42.00, 800.00),
            ("Труба профільна 100х100х4", 50.00, 1200.00)
        ]
        cursor.executemany(
            "INSERT INTO МАТЕРІАЛ (назва, ціна_за_кг, залишок_кг) VALUES (?, ?, ?)",
            materials
        )

        # Додавання користувачів з різними ролями
        workers = [
            ("Адміністратор Системи", "Адміністратор", "+380000000001", "admin", get_hash("admin123")),
            ("Іван Менеджер", "Менеджер", "+380000000002", "manager", get_hash("manager123")),
            ("Петро Майстер", "Майстер виробництва", "+380000000003", "master", get_hash("master123"))
        ]
        cursor.executemany(
            "INSERT INTO ПРАЦІВНИК (повне_імя, посада, телефон, логін, пароль_хеш) VALUES (?, ?, ?, ?, ?)",
            workers
        )