from db.manager import DBManager

# Білий список таблиць для захисту від SQL-ін'єкцій
ALLOWED_TABLES = {
    "КЛІЄНТ", "СТАТУС", "ЗАМОВЛЕННЯ", "ТИП_КОНСТРУКЦІЇ",
    "ПОЗИЦІЯ_ЗАМОВЛЕННЯ", "МАТЕРІАЛ", "ВИКОРИСТАННЯ_МАТЕРІАЛУ",
    "ПРАЦІВНИК", "ВИРОБНИЧЕ_ЗАВДАННЯ"
}

def validate_table(table: str):
    if table not in ALLOWED_TABLES:
        raise ValueError(f"Помилка безпеки: недопустима таблиця {table}")

def insert_record(table: str, **kwargs):
    validate_table(table)
    columns = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" for _ in kwargs)
    values = tuple(kwargs.values())
    with DBManager() as cursor:
        cursor.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", values)
        return cursor.lastrowid

def select_all(table: str):
    validate_table(table)
    with DBManager() as cursor:
        cursor.execute(f"SELECT * FROM {table}")
        return [dict(row) for row in cursor.fetchall()]

def select_by_id(table: str, record_id: int):
    validate_table(table)
    with DBManager() as cursor:
        cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (record_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def update_record(table: str, record_id: int, **kwargs):
    validate_table(table)
    set_clause = ", ".join([f"{col} = ?" for col in kwargs.keys()])
    values = tuple(kwargs.values()) + (record_id,)
    with DBManager() as cursor:
        cursor.execute(f"UPDATE {table} SET {set_clause} WHERE id = ?", values)

def delete_record(table: str, record_id: int):
    validate_table(table)
    with DBManager() as cursor:
        cursor.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))

def get_clients_paginated(search_term="", page=1, limit=10):
    offset = (page - 1) * limit
    with DBManager() as cursor:
        query = """
            SELECT * FROM КЛІЄНТ 
            WHERE повна_назва LIKE ? OR телефон LIKE ? 
            ORDER BY повна_назва LIMIT ? OFFSET ?
        """
        cursor.execute(query, (f"%{search_term}%", f"%{search_term}%", limit, offset))
        return [dict(row) for row in cursor.fetchall()]

def get_clients_count(search_term=""):
    with DBManager() as cursor:
        query = "SELECT COUNT(*) FROM КЛІЄНТ WHERE повна_назва LIKE ? OR телефон LIKE ?"
        cursor.execute(query, (f"%{search_term}%", f"%{search_term}%"))
        return cursor.fetchone()[0]

# db/queries.py (додайте в кінець файлу)
def count_client_orders(client_id: int) -> int:
    with DBManager() as cursor:
        cursor.execute("SELECT COUNT(*) FROM ЗАМОВЛЕННЯ WHERE клієнт_id = ?", (client_id,))
        row = cursor.fetchone()
        return row[0] if row else 0


# db/queries.py (додайте в кінець файлу)

def get_all_clients():
    with DBManager() as cursor:
        cursor.execute("SELECT id, повна_назва FROM КЛІЄНТ ORDER BY повна_назва")
        return [dict(row) for row in cursor.fetchall()]


def get_all_types():
    with DBManager() as cursor:
        cursor.execute("SELECT id, назва, ціна_за_кг FROM ТИП_КОНСТРУКЦІЇ")
        return [dict(row) for row in cursor.fetchall()]


def get_orders_list(search_term=""):
    with DBManager() as cursor:
        query = """
            SELECT з.id, к.повна_назва as клієнт, с.назва as статус, 
                   з.дедлайн, з.термінове, з.загальна_вартість
            FROM ЗАМОВЛЕННЯ з
            JOIN КЛІЄНТ к ON з.клієнт_id = к.id
            JOIN СТАТУС с ON з.статус_id = с.id
            WHERE к.повна_назва LIKE ? OR з.дедлайн LIKE ?
            ORDER BY з.id DESC
        """
        cursor.execute(query, (f"%{search_term}%", f"%{search_term}%"))
        return [dict(row) for row in cursor.fetchall()]


def create_full_order(client_id: int, deadline: str, is_urgent: bool, total_cost: float, items: list):
    with DBManager() as cursor:
        # 1. ЗАМОВЛЕННЯ
        cursor.execute("""
            INSERT INTO ЗАМОВЛЕННЯ (клієнт_id, статус_id, дата_створення, дедлайн, термінове, загальна_вартість)
            VALUES (?, 1, DATE('now'), ?, ?, ?)
        """, (client_id, deadline, is_urgent, total_cost))
        order_id = cursor.lastrowid

        # Отримуємо ID матеріалу за замовчуванням (щоб було що записувати у звіт)
        cursor.execute("SELECT id FROM МАТЕРІАЛ LIMIT 1")
        mat_row = cursor.fetchone()
        default_mat_id = mat_row['id'] if mat_row else 1

        # 2. ПОЗИЦІЇ ЗАМОВЛЕННЯ та ВИКОРИСТАННЯ_МАТЕРІАЛУ
        for item in items:
            cursor.execute("""
                INSERT INTO ПОЗИЦІЯ_ЗАМОВЛЕННЯ 
                (замовлення_id, тип_конструкції_id, кількість, довжина_м, ширина_м, висота_м, маса_кг, вартість)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (order_id, item['type_id'], item['qty'], item['L'], item['W'], item['H'], item['mass'], item['cost']))
            pos_id = cursor.lastrowid

            # ЗАПОВНЮЄМО ТАБЛИЦЮ ДЛЯ ФАЗИ 7!
            cursor.execute("""
                INSERT INTO ВИКОРИСТАННЯ_МАТЕРІАЛУ (позиція_id, матеріал_id, кількість_кг)
                VALUES (?, ?, ?)
            """, (pos_id, default_mat_id, item['mass']))

        # 3. ВИРОБНИЧЕ_ЗАВДАННЯ
        cursor.execute("""
            INSERT INTO ВИРОБНИЧЕ_ЗАВДАННЯ (замовлення_id, статус_id, планова_дата, примітки)
            VALUES (?, 1, ?, 'Створено автоматично при оформленні замовлення')
        """, (order_id, deadline))

        return order_id


def get_order_items(order_id: int):
    with DBManager() as cursor:
        query = """
            SELECT п.id, т.назва AS тип, п.кількість, п.довжина_м, п.ширина_м, п.висота_м, п.маса_кг, п.вартість
            FROM ПОЗИЦІЯ_ЗАМОВЛЕННЯ п
            JOIN ТИП_КОНСТРУКЦІЇ т ON п.тип_конструкції_id = т.id
            WHERE п.замовлення_id = ?
        """
        cursor.execute(query, (order_id,))
        return [dict(row) for row in cursor.fetchall()]

def get_order_tasks(order_id: int):
    with DBManager() as cursor:
        query = """
            SELECT в.id, COALESCE(пр.повне_імя, 'Не призначено') AS працівник, с.назва AS статус, в.планова_дата, в.примітки
            FROM ВИРОБНИЧЕ_ЗАВДАННЯ в
            LEFT JOIN ПРАЦІВНИК пр ON в.працівник_id = пр.id
            JOIN СТАТУС с ON в.статус_id = с.id
            WHERE в.замовлення_id = ?
        """
        cursor.execute(query, (order_id,))
        return [dict(row) for row in cursor.fetchall()]


# db/queries.py (додайте в кінець файлу)

def get_production_tasks(status_filter="Всі"):
    with DBManager() as cursor:
        query = """
            SELECT в.id, з.id AS order_id, к.повна_назва AS клієнт, 
                   COALESCE(пр.повне_імя, 'Не призначено') AS працівник,
                   с.назва AS статус, в.планова_дата, в.фактична_дата
            FROM ВИРОБНИЧЕ_ЗАВДАННЯ в
            JOIN ЗАМОВЛЕННЯ з ON в.замовлення_id = з.id
            JOIN КЛІЄНТ к ON з.клієнт_id = к.id
            LEFT JOIN ПРАЦІВНИК пр ON в.працівник_id = пр.id
            JOIN СТАТУС с ON в.статус_id = с.id
        """
        params = []
        if status_filter != "Всі":
            query += " WHERE с.назва = ?"
            params.append(status_filter)

        query += " ORDER BY в.id DESC"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def get_all_workers():
    with DBManager() as cursor:
        cursor.execute("SELECT id, повне_імя, посада FROM ПРАЦІВНИК")
        return [dict(row) for row in cursor.fetchall()]


def update_task_worker(task_id: int, worker_id: int):
    with DBManager() as cursor:
        cursor.execute("UPDATE ВИРОБНИЧЕ_ЗАВДАННЯ SET працівник_id = ? WHERE id = ?", (worker_id, task_id))


def update_task_status(task_id: int, status_name: str):
    with DBManager() as cursor:
        # Отримуємо ID потрібного статусу
        cursor.execute("SELECT id FROM СТАТУС WHERE назва = ?", (status_name,))
        status_row = cursor.fetchone()

        # Якщо статус "Призупинено" ще не існує в БД (згідно вимог Фази 6), створюємо його
        if not status_row:
            cursor.execute("INSERT INTO СТАТУС (назва) VALUES (?)", (status_name,))
            status_id = cursor.lastrowid
        else:
            status_id = status_row['id']

        # 1. Оновлюємо статус завдання. Якщо "Виконано" (Готово) - фіксуємо поточну дату
        if status_name == "Виконано":
            cursor.execute("UPDATE ВИРОБНИЧЕ_ЗАВДАННЯ SET статус_id = ?, фактична_дата = DATE('now') WHERE id = ?",
                           (status_id, task_id))
        else:
            cursor.execute("UPDATE ВИРОБНИЧЕ_ЗАВДАННЯ SET статус_id = ?, фактична_дата = NULL WHERE id = ?",
                           (status_id, task_id))

        # 2. Тригер синхронізації статусу ЗАМОВЛЕННЯ
        cursor.execute("SELECT замовлення_id FROM ВИРОБНИЧЕ_ЗАВДАННЯ WHERE id = ?", (task_id,))
        order_id = cursor.fetchone()['замовлення_id']

        # Перевіряємо, чи є невиконані завдання для цього замовлення (статус "Виконано" в нашій БД має ID=3)
        cursor.execute("""
            SELECT COUNT(*) FROM ВИРОБНИЧЕ_ЗАВДАННЯ 
            WHERE замовлення_id = ? AND статус_id != (SELECT id FROM СТАТУС WHERE назва = 'Виконано')
        """, (order_id,))
        incomplete_count = cursor.fetchone()[0]

        # Якщо всі завдання 'Виконано' -> Замовлення 'Виконано'
        if incomplete_count == 0:
            cursor.execute(
                "UPDATE ЗАМОВЛЕННЯ SET статус_id = (SELECT id FROM СТАТУС WHERE назва = 'Виконано') WHERE id = ?",
                (order_id,))
        else:
            # Інакше переводимо замовлення у статус 'В роботі'
            cursor.execute(
                "UPDATE ЗАМОВЛЕННЯ SET статус_id = (SELECT id FROM СТАТУС WHERE назва = 'В роботі') WHERE id = ?",
                (order_id,))


# db/queries.py (додайте в кінець файлу)

def get_orders_report(start_date="", end_date="", client_name="Всі", status_name="Всі", is_urgent=False):
    with DBManager() as cursor:
        query = """
            SELECT з.id, к.повна_назва as клієнт, з.дата_створення, з.дедлайн, 
                   с.назва as статус, з.термінове, з.загальна_вартість,
                   COUNT(п.id) as кількість_позицій
            FROM ЗАМОВЛЕННЯ з
            JOIN КЛІЄНТ к ON з.клієнт_id = к.id
            JOIN СТАТУС с ON з.статус_id = с.id
            LEFT JOIN ПОЗИЦІЯ_ЗАМОВЛЕННЯ п ON з.id = п.замовлення_id
            WHERE 1=1
        """
        params = []

        if start_date:
            query += " AND з.дата_створення >= ?"
            params.append(start_date)
        if end_date:
            query += " AND з.дата_створення <= ?"
            params.append(end_date)
        if client_name != "Всі":
            query += " AND к.повна_назва = ?"
            params.append(client_name)
        if status_name != "Всі":
            query += " AND с.назва = ?"
            params.append(status_name)
        if is_urgent:
            query += " AND з.термінове = 1"

        query += " GROUP BY з.id ORDER BY з.id DESC"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def get_materials_report(start_date="", end_date=""):
    with DBManager() as cursor:
        query = """
            SELECT м.назва, SUM(вм.кількість_кг) as витрачено_кг, 
                   SUM(вм.кількість_кг * м.ціна_за_кг) as загальна_вартість
            FROM ВИКОРИСТАННЯ_МАТЕРІАЛУ вм
            JOIN МАТЕРІАЛ м ON вм.матеріал_id = м.id
            JOIN ПОЗИЦІЯ_ЗАМОВЛЕННЯ п ON вм.позиція_id = п.id
            JOIN ЗАМОВЛЕННЯ з ON п.замовлення_id = з.id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND з.дата_створення >= ?"
            params.append(start_date)
        if end_date:
            query += " AND з.дата_створення <= ?"
            params.append(end_date)

        query += " GROUP BY м.id ORDER BY витрачено_кг DESC"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]