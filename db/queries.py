# db/queries.py
from db.manager import DBManager


def insert_record(table: str, **kwargs):
    columns = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" for _ in kwargs)
    values = tuple(kwargs.values())

    with DBManager() as cursor:
        cursor.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", values)
        return cursor.lastrowid


def select_all(table: str):
    with DBManager() as cursor:
        cursor.execute(f"SELECT * FROM {table}")
        return [dict(row) for row in cursor.fetchall()]


def select_by_id(table: str, record_id: int):
    with DBManager() as cursor:
        cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (record_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def update_record(table: str, record_id: int, **kwargs):
    set_clause = ", ".join([f"{col} = ?" for col in kwargs.keys()])
    values = tuple(kwargs.values()) + (record_id,)

    with DBManager() as cursor:
        cursor.execute(f"UPDATE {table} SET {set_clause} WHERE id = ?", values)


def delete_record(table: str, record_id: int):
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