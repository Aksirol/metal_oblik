# db/create_tables.py
from db.manager import DBManager

def create_all_tables():
    with DBManager() as cursor:
        # 1. КЛІЄНТ
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS КЛІЄНТ (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            повна_назва TEXT NOT NULL,
            телефон TEXT,
            email TEXT,
            адреса TEXT
        )""")

        # 2. СТАТУС
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS СТАТУС (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            назва TEXT NOT NULL
        )""")

        # 3. ЗАМОВЛЕННЯ
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS ЗАМОВЛЕННЯ (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            клієнт_id INTEGER,
            статус_id INTEGER,
            дата_створення DATE,
            дедлайн DATE,
            термінове BOOLEAN,
            загальна_вартість DECIMAL(10, 2),
            FOREIGN KEY(клієнт_id) REFERENCES КЛІЄНТ(id),
            FOREIGN KEY(статус_id) REFERENCES СТАТУС(id)
        )""")

        # 4. ТИП_КОНСТРУКЦІЇ
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS ТИП_КОНСТРУКЦІЇ (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            назва TEXT NOT NULL,
            опис TEXT,
            ціна_за_кг DECIMAL(10, 2)
        )""")

        # 5. ПОЗИЦІЯ_ЗАМОВЛЕННЯ
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS ПОЗИЦІЯ_ЗАМОВЛЕННЯ (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            замовлення_id INTEGER,
            тип_конструкції_id INTEGER,
            кількість INTEGER,
            довжина_м DECIMAL(10, 2),
            ширина_м DECIMAL(10, 2),
            висота_м DECIMAL(10, 2),
            маса_кг DECIMAL(10, 2),
            вартість DECIMAL(10, 2),
            FOREIGN KEY(замовлення_id) REFERENCES ЗАМОВЛЕННЯ(id),
            FOREIGN KEY(тип_конструкції_id) REFERENCES ТИП_КОНСТРУКЦІЇ(id)
        )""")

        # 6. МАТЕРІАЛ
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS МАТЕРІАЛ (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            назва TEXT NOT NULL,
            ціна_за_кг DECIMAL(10, 2),
            залишок_кг DECIMAL(10, 2)
        )""")

        # 7. ВИКОРИСТАННЯ_МАТЕРІАЛУ
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS ВИКОРИСТАННЯ_МАТЕРІАЛУ (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            позиція_id INTEGER,
            матеріал_id INTEGER,
            кількість_кг DECIMAL(10, 2),
            FOREIGN KEY(позиція_id) REFERENCES ПОЗИЦІЯ_ЗАМОВЛЕННЯ(id),
            FOREIGN KEY(матеріал_id) REFERENCES МАТЕРІАЛ(id)
        )""")

        # 8. ПРАЦІВНИК (Оновлено для Фази 3)
        cursor.execute("""
                CREATE TABLE IF NOT EXISTS ПРАЦІВНИК (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    повне_імя TEXT NOT NULL,
                    посада TEXT,
                    телефон TEXT,
                    логін TEXT UNIQUE,
                    пароль_хеш TEXT
                )""")

        # 9. ВИРОБНИЧЕ_ЗАВДАННЯ
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS ВИРОБНИЧЕ_ЗАВДАННЯ (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            замовлення_id INTEGER,
            працівник_id INTEGER,
            статус_id INTEGER,
            планова_дата DATE,
            фактична_дата DATE,
            примітки TEXT,
            FOREIGN KEY(замовлення_id) REFERENCES ЗАМОВЛЕННЯ(id),
            FOREIGN KEY(працівник_id) REFERENCES ПРАЦІВНИК(id),
            FOREIGN KEY(статус_id) REFERENCES СТАТУС(id)
        )""")