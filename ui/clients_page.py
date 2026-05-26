# ui/clients_page.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import db.queries as q
from utils.validators import validate_email, validate_phone, is_not_empty
import sqlite3


class ClientForm(ctk.CTkToplevel):
    def __init__(self, master, refresh_callback, client_id=None):
        super().__init__(master)
        self.title("Дані клієнта")
        self.geometry("400x400")
        self.refresh_callback = refresh_callback
        self.client_id = client_id

        # Перехоплення фокусу на модальне вікно
        self.grab_set()

        self.name_entry = ctk.CTkEntry(self, placeholder_text="Повна назва *")
        self.name_entry.pack(pady=10, padx=20, fill="x")

        self.phone_entry = ctk.CTkEntry(self, placeholder_text="Телефон (10+ цифр) *")
        self.phone_entry.pack(pady=10, padx=20, fill="x")

        self.email_entry = ctk.CTkEntry(self, placeholder_text="Email")
        self.email_entry.pack(pady=10, padx=20, fill="x")

        self.address_entry = ctk.CTkEntry(self, placeholder_text="Адреса")
        self.address_entry.pack(pady=10, padx=20, fill="x")

        self.error_label = ctk.CTkLabel(self, text="", text_color="red")
        self.error_label.pack(pady=5)

        ctk.CTkButton(self, text="Зберегти", command=self.save_client).pack(pady=20)

        if self.client_id:
            self.load_data()

    def load_data(self):
        client = q.select_by_id("КЛІЄНТ", self.client_id)
        if client:
            self.name_entry.insert(0, client['повна_назва'])
            self.phone_entry.insert(0, client['телефон'] or "")
            self.email_entry.insert(0, client['email'] or "")
            self.address_entry.insert(0, client['адреса'] or "")

    def save_client(self):
        # Додаємо .strip(), щоб уникнути "порожніх" пробілів
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_entry.get().strip()
        self.email_entry.configure(border_color=["#979DA2", "#565B5E"])

        # 1. Валідація назви
        if not is_not_empty(name):
            self.error_label.configure(text="Помилка: Назва обов'язкова!")
            return  # <- КРИТИЧНО ВАЖЛИВО! Зупиняє збереження

        # 2. Валідація телефону
        if not validate_phone(phone):
            self.error_label.configure(text="Помилка: Некоректний телефон (10-12 цифр)!")
            return  # <- КРИТИЧНО ВАЖЛИВО! Зупиняє збереження

        # 3. Валідація email (якщо він введений)
        if email and not validate_email(email):
            self.email_entry.configure(border_color="red")  # Підсвічуємо червоним
            self.error_label.configure(text="Помилка: Некоректний формат Email!")
            return

        # Якщо всі перевірки пройдені, очищаємо текст помилки
        self.error_label.configure(text="")

        # Збереження в БД
        if self.client_id:
            q.update_record("КЛІЄНТ", self.client_id, повна_назва=name, телефон=phone, email=email, адреса=address)
        else:
            q.insert_record("КЛІЄНТ", повна_назва=name, телефон=phone, email=email, адреса=address)

        self.refresh_callback()
        self.destroy()


class ClientsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")

        self.page = 1
        self.limit = 10
        self.search_term = ""

        # Верхня панель (Пошук + Кнопки)
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=20, pady=20)

        self.search_entry = ctk.CTkEntry(top_frame, placeholder_text="Пошук клієнта...")
        self.search_entry.pack(side="left", padx=(0, 10))
        # Прив'язка натискання клавіш для "живого" пошуку (Для T4.3)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)

        # Кнопки керування
        ctk.CTkButton(top_frame, text="+ Додати клієнта", fg_color="green", hover_color="darkgreen",
                      command=self.add_client).pack(side="right")
        ctk.CTkButton(top_frame, text="Видалити", fg_color="red", hover_color="darkred",
                      command=self.delete_client).pack(side="right", padx=10)

        # Налаштування стилю таблиці (Treeview)
        # Налаштування стилю таблиці (Treeview)
        style = ttk.Style()
        style.theme_use("default")

        # Збільшуємо шрифт та висоту рядків для самих даних
        style.configure("Treeview",
                        background="#2b2b2b",
                        foreground="white",
                        fieldbackground="#2b2b2b",
                        borderwidth=0,
                        rowheight=35,  # Збільшена висота рядка
                        font=("Arial", 12))  # Більший шрифт

        # Збільшуємо шрифт та відступи для заголовків колонок
        style.configure("Treeview.Heading",
                        background="#1f538d",
                        foreground="white",
                        relief="flat",
                        font=("Arial", 13, "bold"),  # Жирний та більший шрифт
                        padding=(0, 5))  # Відступи зверху і знизу

        style.map('Treeview', background=[('selected', '#14375e')])

        # Таблиця
        columns = ("id", "name", "phone", "email")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Повна назва")
        self.tree.heading("phone", text="Телефон")
        self.tree.heading("email", text="Email")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=300)
        self.tree.column("phone", width=150)
        self.tree.column("email", width=200)

        self.tree.pack(fill="both", expand=True, padx=20)
        self.tree.bind("<Double-1>", self.edit_client)

        # Пагінація
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkButton(bottom_frame, text="< Назад", width=80, command=self.prev_page).pack(side="left")
        self.page_label = ctk.CTkLabel(bottom_frame, text="Сторінка 1")
        self.page_label.pack(side="left", expand=True)
        ctk.CTkButton(bottom_frame, text="Вперед >", width=80, command=self.next_page).pack(side="right")

        self.load_data()

    def apply_search(self):
        self.search_term = self.search_entry.get()
        self.page = 1
        self.load_data()

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        clients = q.get_clients_paginated(self.search_term, self.page, self.limit)
        for client in clients:
            self.tree.insert("", "end",
                             values=(client['id'], client['повна_назва'], client['телефон'], client['email']))

        total = q.get_clients_count(self.search_term)
        max_pages = (total + self.limit - 1) // self.limit or 1
        self.page_label.configure(text=f"Сторінка {self.page} з {max_pages}")

    def prev_page(self):
        if self.page > 1:
            self.page -= 1
            self.load_data()

    def next_page(self):
        total = q.get_clients_count(self.search_term)
        if self.page * self.limit < total:
            self.page += 1
            self.load_data()

    def add_client(self):
        ClientForm(self, refresh_callback=self.load_data)

    def edit_client(self, event):
        selected = self.tree.selection()
        if selected:
            client_id = self.tree.item(selected[0])['values'][0]
            ClientForm(self, refresh_callback=self.load_data, client_id=client_id)

    def on_search_change(self, event):
        self.search_term = self.search_entry.get()
        self.page = 1
        self.load_data()

    def delete_client(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Увага", "Оберіть клієнта для видалення")
            return

        client_id = self.tree.item(selected[0])['values'][0]

        # Захист від видалення (Для T4.5)
        if q.count_client_orders(client_id) > 0:
            if not messagebox.askyesno("Увага", "Є активні замовлення. Продовжити?"):
                return

        # Спроба видалення з перехопленням IntegrityError
        try:
            q.delete_record("КЛІЄНТ", client_id)
            self.load_data()
        except sqlite3.IntegrityError:
            messagebox.showerror("Помилка БД",
                                 "Неможливо видалити клієнта! Спочатку необхідно видалити або перенести всі його замовлення.")