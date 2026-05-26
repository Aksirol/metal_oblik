# ui/orders_page.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import db.queries as q
from datetime import datetime, timedelta
import re

STEEL_DENSITY = 7850.0  # кг/м3


class OrderForm(ctk.CTkToplevel):
    def __init__(self, master, refresh_callback):
        super().__init__(master)
        self.title("Оформлення замовлення")
        self.geometry("950x700")
        self.refresh_callback = refresh_callback
        self.grab_set()

        self.clients = q.get_all_clients()
        self.types = q.get_all_types()
        self.item_rows = []

        if not self.clients or not self.types:
            messagebox.showerror("Помилка",
                                 "Для створення замовлення потрібні клієнти та типи конструкцій у довідниках.")
            self.destroy()
            return

        self.build_header()
        self.build_items_area()
        self.build_footer()

        # Додаємо перший порожній рядок за замовчуванням
        self.add_item_row()

    def build_header(self):
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=20, pady=10)

        client_names = [f"{c['id']} - {c['повна_назва']}" for c in self.clients]
        self.client_var = ctk.StringVar(value=client_names[0])
        ctk.CTkLabel(header_frame, text="Клієнт:").pack(side="left", padx=5)
        ctk.CTkComboBox(header_frame, values=client_names, variable=self.client_var, width=250).pack(side="left",
                                                                                                     padx=5)

        self.deadline_var = ctk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ctk.CTkLabel(header_frame, text="Дедлайн (РРРР-ММ-ДД):").pack(side="left", padx=(20, 5))
        ctk.CTkEntry(header_frame, textvariable=self.deadline_var, width=120).pack(side="left", padx=5)

        self.urgent_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(header_frame, text="Термінове", variable=self.urgent_var).pack(side="left", padx=20)

    def build_items_area(self):
        ctk.CTkLabel(self, text="Позиції замовлення:", font=("Arial", 14, "bold")).pack(anchor="w", padx=20,
                                                                                        pady=(10, 0))

        self.scroll_frame = ctk.CTkScrollableFrame(self, height=400)
        self.scroll_frame.pack(fill="x", padx=20, pady=5)

        # Заголовки колонок
        hdr = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        hdr.pack(fill="x", pady=2)
        ctk.CTkLabel(hdr, text="Тип конструкції", width=150).pack(side="left", padx=2)
        ctk.CTkLabel(hdr, text="Д (м)", width=60).pack(side="left", padx=2)
        ctk.CTkLabel(hdr, text="Ш (м)", width=60).pack(side="left", padx=2)
        ctk.CTkLabel(hdr, text="В (м)", width=60).pack(side="left", padx=2)
        ctk.CTkLabel(hdr, text="К-сть", width=60).pack(side="left", padx=2)
        ctk.CTkLabel(hdr, text="Маса (кг)", width=100).pack(side="left", padx=2)
        ctk.CTkLabel(hdr, text="Вартість", width=100).pack(side="left", padx=2)

    def add_item_row(self):
        row = ctk.CTkFrame(self.scroll_frame)
        row.pack(fill="x", pady=2)

        type_names = [f"{t['id']} - {t['назва']}" for t in self.types]
        type_var = ctk.StringVar(value=type_names[0])

        cb_type = ctk.CTkComboBox(row, values=type_names, variable=type_var, width=150, command=self.recalculate)
        cb_type.pack(side="left", padx=2)

        # Функція для створення полів вводу з прив'язкою до перерахунку
        def make_entry():
            e = ctk.CTkEntry(row, width=60)
            e.insert(0, "0")
            e.bind("<KeyRelease>", self.recalculate)
            e.pack(side="left", padx=2)
            return e

        e_L = make_entry()
        e_W = make_entry()
        e_H = make_entry()
        e_Q = make_entry()
        e_Q.delete(0, 'end')
        e_Q.insert(0, "1")

        lbl_mass = ctk.CTkLabel(row, text="0.00", width=100)
        lbl_mass.pack(side="left", padx=2)
        lbl_cost = ctk.CTkLabel(row, text="0.00", width=100)
        lbl_cost.pack(side="left", padx=2)

        btn_del = ctk.CTkButton(row, text="X", width=30, fg_color="red", command=lambda r=row: self.delete_row(r))
        btn_del.pack(side="left", padx=10)

        self.item_rows.append({
            'frame': row, 'type_var': type_var,
            'e_L': e_L, 'e_W': e_W, 'e_H': e_H, 'e_Q': e_Q,
            'lbl_mass': lbl_mass, 'lbl_cost': lbl_cost
        })

    def delete_row(self, row_frame):
        if len(self.item_rows) > 1:
            row_frame.destroy()
            self.item_rows = [r for r in self.item_rows if r['frame'] != row_frame]
            self.recalculate()

    def get_float(self, entry):
        try:
            return float(entry.get().replace(',', '.'))
        except ValueError:
            return 0.0

    def recalculate(self, event=None):
        total_order_cost = 0.0

        for row in self.item_rows:
            L = self.get_float(row['e_L'])
            W = self.get_float(row['e_W'])
            H = self.get_float(row['e_H'])
            Q = int(self.get_float(row['e_Q']))

            # Витягуємо ID типу і знаходимо ціну
            type_id = int(row['type_var'].get().split(" - ")[0])
            price_per_kg = next(t['ціна_за_кг'] for t in self.types if t['id'] == type_id)

            # Формула: Об'єм * Густина * Кількість
            volume = L * W * H
            mass_per_unit = volume * STEEL_DENSITY
            total_mass = mass_per_unit * Q
            cost = total_mass * price_per_kg

            row['lbl_mass'].configure(text=f"{total_mass:.2f}")
            row['lbl_cost'].configure(text=f"{cost:.2f}")
            total_order_cost += cost

        self.total_lbl.configure(text=f"Загальна вартість: {total_order_cost:.2f} грн")

    def build_footer(self):
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=20, pady=10)

        ctk.CTkButton(footer, text="+ Додати позицію", command=self.add_item_row).pack(side="left")

        self.total_lbl = ctk.CTkLabel(footer, text="Загальна вартість: 0.00 грн", font=("Arial", 16, "bold"))
        self.total_lbl.pack(side="left", padx=40)

        ctk.CTkButton(footer, text="Зберегти замовлення", fg_color="green", hover_color="darkgreen",
                      command=self.save_order).pack(side="right")

    def save_order(self):
        deadline_str = self.deadline_var.get().strip()
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", deadline_str):
            messagebox.showerror("Помилка", "Формат дедлайну має бути РРРР-ММ-ДД")
            return

        # Перевірка на дату в минулому (Для T5.6)
        try:
            deadline_date = datetime.strptime(deadline_str, "%Y-%m-%d").date()
            if deadline_date < datetime.now().date():
                # Показуємо попередження, але НЕ робимо return (збереження не блокується)
                messagebox.showwarning("Увага", "Дата у минулому! Замовлення буде збережено, але зверніть увагу на терміни.")
        except ValueError:
            messagebox.showerror("Помилка", "Неіснуюча дата!")
            return

        client_id = int(self.client_var.get().split(" - ")[0])
        is_urgent = self.urgent_var.get()
        items_data = []
        total_cost = 0.0

        for row in self.item_rows:
            mass = float(row['lbl_mass'].cget("text"))
            cost = float(row['lbl_cost'].cget("text"))
            if mass > 0:
                items_data.append({
                    'type_id': int(row['type_var'].get().split(" - ")[0]),
                    'qty': int(self.get_float(row['e_Q'])),
                    'L': self.get_float(row['e_L']),
                    'W': self.get_float(row['e_W']),
                    'H': self.get_float(row['e_H']),
                    'mass': mass,
                    'cost': cost
                })
                total_cost += cost

        # Блокування порожнього замовлення (Для T5.5)
        if not items_data:
            messagebox.showerror("Помилка", "Додайте хоча б одну позицію з ненульовими габаритами!")
            return

        try:
            q.create_full_order(client_id, deadline_str, is_urgent, total_cost, items_data)
            messagebox.showinfo("Успіх", "Замовлення та виробниче завдання успішно створені!")
            self.refresh_callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Помилка БД", str(e))


# ui/orders_page.py (новий клас вікна деталей)

class OrderDetailsWindow(ctk.CTkToplevel):
    def __init__(self, master, order_id):
        super().__init__(master)
        self.title(f"Специфікація замовлення №{order_id}")
        self.geometry("850x600")
        self.grab_set()

        # Заголовок вікна
        ctk.CTkLabel(
            self,
            text=f"Детальний перегляд замовлення №{order_id}",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=15)

        # 1. Секція металоконструкцій
        ctk.CTkLabel(self, text="Перелік металоконструкцій у замовленні:", font=ctk.CTkFont(weight="bold")).pack(
            anchor="w", padx=25, pady=(10, 5))

        columns = ("type", "dimensions", "qty", "mass", "cost")
        self.tree_items = ttk.Treeview(self, columns=columns, show="headings", height=6)
        self.tree_items.heading("type", text="Тип конструкції")
        self.tree_items.heading("dimensions", text="Габарити (ДхШхВ, м)")
        self.tree_items.heading("qty", text="К-сть")
        self.tree_items.heading("mass", text="Маса разом (кг)")
        self.tree_items.heading("cost", text="Вартість (грн)")

        self.tree_items.column("type", width=220)
        self.tree_items.column("dimensions", width=160, anchor="center")
        self.tree_items.column("qty", width=60, anchor="center")
        self.tree_items.column("mass", width=120, anchor="e")
        self.tree_items.column("cost", width=120, anchor="e")
        self.tree_items.pack(fill="x", padx=25, pady=5)

        # 2. Секція виробничих завдань
        ctk.CTkLabel(self, text="Пов'язані виробничі завдання та хід виконання:", font=ctk.CTkFont(weight="bold")).pack(
            anchor="w", padx=25, pady=(20, 5))

        task_cols = ("id", "worker", "status", "date", "notes")
        self.tree_tasks = ttk.Treeview(self, columns=task_cols, show="headings", height=4)
        self.tree_tasks.heading("id", text="№ Завдання")
        self.tree_tasks.heading("worker", text="Відповідальний майстер")
        self.tree_tasks.heading("status", text="Статус")
        self.tree_tasks.heading("date", text="Плановий дедлайн")
        self.tree_tasks.heading("notes", text="Примітки")

        self.tree_tasks.column("id", width=90, anchor="center")
        self.tree_tasks.column("worker", width=200)
        self.tree_tasks.column("status", width=110, anchor="center")
        self.tree_tasks.column("date", width=130, anchor="center")
        self.tree_tasks.column("notes", width=250)
        self.tree_tasks.pack(fill="x", padx=25, pady=5)

        # Завантаження даних
        self.load_order_details(order_id)

    def load_order_details(self, order_id):
        # Налаштування стилів для таблиць всередині вікна деталей
        style = ttk.Style()
        style.configure("Treeview", rowheight=30, font=("Arial", 11))

        # Заповнюємо таблицю позицій металоконструкцій
        for item in q.get_order_items(order_id):
            dim_str = f"{item['довжина_м']} x {item['ширина_м']} x {item['висота_м']}"
            self.tree_items.insert("", "end", values=(
                item['тип'], dim_str, item['кількість'],
                f"{item['маса_кг']:.2f}", f"{item['вартість']:.2f}"
            ))

        # Заповнюємо таблицю виробничих завдань
        for task in q.get_order_tasks(order_id):
            self.tree_tasks.insert("", "end", values=(
                task['id'], task['працівник'], task['статус'],
                task['планова_дата'], task['примітки']
            ))

class OrdersPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")

        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=20, pady=20)

        self.search_entry = ctk.CTkEntry(top_frame, placeholder_text="Пошук (клієнт або дата)...")
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.load_data())

        ctk.CTkButton(top_frame, text="+ Оформити замовлення", fg_color="green", hover_color="darkgreen",
                      command=self.add_order).pack(side="right")

        style = ttk.Style()
        style.configure("Treeview", rowheight=35, font=("Arial", 12))
        style.configure("Treeview.Heading", font=("Arial", 13, "bold"), padding=(0, 5))

        columns = ("id", "client", "status", "deadline", "urgent", "cost")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        self.tree.heading("id", text="№")
        self.tree.heading("client", text="Клієнт")
        self.tree.heading("status", text="Статус")
        self.tree.heading("deadline", text="Дедлайн")
        self.tree.heading("urgent", text="Термінове")
        self.tree.heading("cost", text="Сума (грн)")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("client", width=250)
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("deadline", width=120, anchor="center")
        self.tree.column("urgent", width=100, anchor="center")
        self.tree.column("cost", width=120, anchor="e")

        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        # Прив'язка подвійного кліку для перегляду деталей замовлення
        self.tree.bind("<Double-1>", self.show_order_details)

        self.load_data()

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search_term = self.search_entry.get()
        for order in q.get_orders_list(search_term):
            urgent_str = "Так" if order['термінове'] else "Ні"
            self.tree.insert("", "end", values=(
                order['id'], order['клієнт'], order['статус'],
                order['дедлайн'], urgent_str, f"{order['загальна_вартість']:.2f}"
            ))

    def add_order(self):
        OrderForm(self, refresh_callback=self.load_data)

    def show_order_details(self, event):
        selected = self.tree.selection()
        if selected:
            # Витягуємо ID замовлення з першої колонки виділеного рядка
            order_id = self.tree.item(selected[0])['values'][0]
            # Відкриваємо модальне вікно деталей
            OrderDetailsWindow(self, order_id)