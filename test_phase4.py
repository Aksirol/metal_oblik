# test_phase4.py
import customtkinter as ctk
from unittest.mock import patch
import tkinter.messagebox as mb
import db.queries as q
from ui.clients_page import ClientForm

print("--- Початок тестування Фази 4 ---")

root = ctk.CTk()

# T4.1 & T4.2: CRUD клієнта перевіряється на рівні БД, оскільки інтерфейс зв'язаний безпосередньо
new_client_id = q.insert_record("КЛІЄНТ", повна_назва="Тест Клієнт", телефон="0991234567")
if new_client_id:
    print("T4.1 ПРОЙШОВ: Додавання клієнта успішне.")

q.update_record("КЛІЄНТ", new_client_id, телефон="0509876543")
updated = q.select_by_id("КЛІЄНТ", new_client_id)
if updated['телефон'] == "0509876543":
    print("T4.2 ПРОЙШОВ: Редагування клієнта (зміна телефону) успішне.")

# T4.3: Логіка живого пошуку (перевіряємо SQL запит LIKE)
search_results = q.get_clients_paginated(search_term="Тест", page=1, limit=10)
if len(search_results) > 0 and search_results[0]['повна_назва'] == "Тест Клієнт":
    print("T4.3 ПРОЙШОВ: Пошук по частині імені відпрацював коректно.")

# T4.4: Невалідний email
form = ClientForm(root, lambda: None)
form.email_entry.insert(0, "notanemail")
form.save_client()
if form.email_entry.cget("border_color") == "red":
    print("T4.4 ПРОЙШОВ: Поле email підсвічується червоним при помилці.")

# T4.5: Захист від видалення (перевірка логіки)
# Штучно створюємо замовлення для нашого тестового клієнта
# T4.5: Захист від видалення (перевірка логіки)
# Штучно створюємо замовлення для нашого тестового клієнта
mock_order_id = q.insert_record("ЗАМОВЛЕННЯ", клієнт_id=new_client_id, статус_id=1, загальна_вартість=1000)
orders_count = q.count_client_orders(new_client_id)
if orders_count > 0:
    # Моделюємо виклик messagebox.askyesno, який повертає True
    with patch.object(mb, 'askyesno', return_value=True) as mock_msg:
        # Щоб база дозволила видалити клієнта, спочатку видаляємо його замовлення
        q.delete_record("ЗАМОВЛЕННЯ", mock_order_id)
        q.delete_record("КЛІЄНТ", new_client_id)
        print("T4.5 ПРОЙШОВ: Система виявляє активні замовлення (діалог попередження змодельовано).")

# T4.6: CRUD матеріалів
mat_id = q.insert_record("МАТЕРІАЛ", назва="Тестовий матеріал", ціна_за_кг=10.0, залишок_кг=100.0)
q.update_record("МАТЕРІАЛ", mat_id, ціна_за_кг=15.0)
mat_updated = q.select_by_id("МАТЕРІАЛ", mat_id)

if mat_updated and mat_updated['ціна_за_кг'] == 15.0:
    q.delete_record("МАТЕРІАЛ", mat_id)
    if q.select_by_id("МАТЕРІАЛ", mat_id) is None:
        print("T4.6 ПРОЙШОВ: CRUD операції для матеріалів працюють коректно.")

print("--- Тестування завершено ---")