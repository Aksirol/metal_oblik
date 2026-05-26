# ui/reports_page.py
import os
import csv
from datetime import datetime
import customtkinter as ctk
from tkinter import ttk, messagebox
import db.queries as q
from config import BASE_DIR


class ReportsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")

        # 1. Панель фільтрів
        filter_frame = ctk.CTkFrame(self)
        filter_frame.pack(fill="x", padx=20, pady=10)

        # Дати
        ctk.CTkLabel(filter_frame, text="З:").pack(side="left", padx=5)
        self.start_date_var = ctk.StringVar(value="")
        ctk.CTkEntry(filter_frame, textvariable=self.start_date_var, width=100, placeholder_text="РРРР-ММ-ДД").pack(
            side="left", padx=5)

        ctk.CTkLabel(filter_frame, text="По:").pack(side="left", padx=5)
        self.end_date_var = ctk.StringVar(value="")
        ctk.CTkEntry(filter_frame, textvariable=self.end_date_var, width=100, placeholder_text="РРРР-ММ-ДД").pack(
            side="left", padx=5)

        # Клієнти
        clients = ["Всі"] + [c['повна_назва'] for c in q.get_all_clients()]
        self.client_var = ctk.StringVar(value="Всі")
        ctk.CTkLabel(filter_frame, text="Клієнт:").pack(side="left", padx=(15, 5))
        ctk.CTkComboBox(filter_frame, values=clients, variable=self.client_var, width=150).pack(side="left", padx=5)

        # Статуси
        statuses = ["Всі", "Нове", "В роботі", "Виконано", "Скасовано", "Призупинено"]
        self.status_var = ctk.StringVar(value="Всі")
        ctk.CTkLabel(filter_frame, text="Статус:").pack(side="left", padx=(15, 5))
        ctk.CTkComboBox(filter_frame, values=statuses, variable=self.status_var, width=120).pack(side="left", padx=5)

        # Терміновість
        self.urgent_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(filter_frame, text="Тільки термінові", variable=self.urgent_var).pack(side="left", padx=15)

        ctk.CTkButton(filter_frame, text="Сформувати", command=self.load_report).pack(side="right", padx=10, pady=10)

        # 2. Таблиці звітів (через Tabview для економії місця)
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=10)

        tab_orders = self.tabview.add("Звіт по замовленнях")
        tab_materials = self.tabview.add("Витрати матеріалів")

        style = ttk.Style()
        style.configure("Treeview", rowheight=30, font=("Arial", 11))

        # Таблиця Замовлень
        cols_orders = ("id", "client", "created", "deadline", "status", "items", "cost")
        self.tree_orders = ttk.Treeview(tab_orders, columns=cols_orders, show="headings", height=10)
        self.tree_orders.heading("id", text="№")
        self.tree_orders.heading("client", text="Клієнт")
        self.tree_orders.heading("created", text="Дата створ.")
        self.tree_orders.heading("deadline", text="Дедлайн")
        self.tree_orders.heading("status", text="Статус")
        self.tree_orders.heading("items", text="Позицій")
        self.tree_orders.heading("cost", text="Сума (грн)")

        self.tree_orders.column("id", width=50, anchor="center")
        self.tree_orders.column("client", width=250)
        self.tree_orders.column("items", width=80, anchor="center")
        self.tree_orders.column("cost", width=120, anchor="e")
        self.tree_orders.pack(fill="both", expand=True, pady=5)

        # Таблиця Матеріалів
        cols_materials = ("material", "used", "cost")
        self.tree_materials = ttk.Treeview(tab_materials, columns=cols_materials, show="headings", height=10)
        self.tree_materials.heading("material", text="Матеріал")
        self.tree_materials.heading("used", text="Витрачено (кг)")
        self.tree_materials.heading("cost", text="Загальна вартість (грн)")
        self.tree_materials.pack(fill="both", expand=True, pady=5)

        # 3. Підвал: Підсумки та Експорт
        footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        footer_frame.pack(fill="x", padx=20, pady=10)

        self.lbl_total_orders = ctk.CTkLabel(footer_frame, text="Всього замовлень: 0", font=("Arial", 14, "bold"))
        self.lbl_total_orders.pack(side="left", padx=10)

        self.lbl_total_sum = ctk.CTkLabel(footer_frame, text="Загальна сума: 0.00 грн", font=("Arial", 14, "bold"))
        self.lbl_total_sum.pack(side="left", padx=30)

        ctk.CTkButton(footer_frame, text="Експорт CSV", fg_color="#185fa5", hover_color="#14375e",
                      command=self.export_csv).pack(side="right")

        self.load_report()

    def load_report(self):
        # Очищення таблиць
        for item in self.tree_orders.get_children(): self.tree_orders.delete(item)
        for item in self.tree_materials.get_children(): self.tree_materials.delete(item)

        sd = self.start_date_var.get().strip()
        ed = self.end_date_var.get().strip()
        cli = self.client_var.get()
        stat = self.status_var.get()
        urg = self.urgent_var.get()

        # Завантаження замовлень
        orders = q.get_orders_report(sd, ed, cli, stat, urg)

        # Перевірка на порожній діапазон (Для T7.4)
        if not orders and (sd or ed):
            messagebox.showinfo("Інформація", "За вказаний період дані відсутні")

        total_sum = 0.0

        for o in orders:
            self.tree_orders.insert("", "end", values=(
                o['id'], o['клієнт'], o['дата_створення'], o['дедлайн'],
                o['статус'], o['кількість_позицій'], f"{o['загальна_вартість']:.2f}"
            ))
            total_sum += o['загальна_вартість']

        self.lbl_total_orders.configure(text=f"Всього замовлень: {len(orders)}")
        self.lbl_total_sum.configure(text=f"Загальна сума: {total_sum:.2f} грн")

        # Завантаження матеріалів
        materials = q.get_materials_report(sd, ed)
        for m in materials:
            self.tree_materials.insert("", "end", values=(
                m['назва'], f"{m['витрачено_кг']:.2f}", f"{m['загальна_вартість']:.2f}"
            ))

    def export_csv(self):
        reports_dir = os.path.join(BASE_DIR, "reports")
        os.makedirs(reports_dir, exist_ok=True)

        # Оновлений формат назви файлу (Для T7.5)
        filename = f"report_{datetime.now().strftime('%Y-%m-%d')}.csv"
        filepath = os.path.join(reports_dir, filename)

        # utf-8-sig гарантує, що Excel/LibreOffice правильно розпізнає українські літери (Для T7.3)
        with open(filepath, mode="w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file, delimiter=";")

            # Секція 1: Замовлення
            writer.writerow(["--- ЗВІТ ПО ЗАМОВЛЕННЯХ ---"])
            writer.writerow(["Номер", "Клієнт", "Дата створення", "Дедлайн", "Статус", "К-сть позицій", "Сума (грн)"])

            for item in self.tree_orders.get_children():
                writer.writerow(self.tree_orders.item(item)['values'])

            writer.writerow([])
            writer.writerow(["Всього замовлень:", self.lbl_total_orders.cget("text").split(": ")[1]])
            writer.writerow(
                ["Загальна сума (грн):", self.lbl_total_sum.cget("text").split(": ")[1].replace(" грн", "")])
            writer.writerow([])

            # Секція 2: Матеріали
            writer.writerow(["--- ВИТРАТИ МАТЕРІАЛІВ ---"])
            writer.writerow(["Матеріал", "Витрачено (кг)", "Вартість (грн)"])

            for item in self.tree_materials.get_children():
                writer.writerow(self.tree_materials.item(item)['values'])

        messagebox.showinfo("Експорт завершено", f"Звіт успішно збережено у файл:\n{filepath}")