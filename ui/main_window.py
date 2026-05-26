# ui/main_window.py
import customtkinter as ctk
from models.session import Session
from ui.clients_page import ClientsPage
from ui.dictionaries_page import DictionariesPage
from ui.orders_page import OrdersPage


class MainFrame(ctk.CTkFrame):
    def __init__(self, master, on_logout):
        super().__init__(master)
        self.on_logout = on_logout
        self.user = Session.current_user

        # Захист переходу на захищену сторінку
        if not Session.is_authenticated():
            self.on_logout()
            return

        self.role = self.user['посада']

        # Layout: Бічне меню зліва, контент справа
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")

        self.content_area = ctk.CTkFrame(self, corner_radius=0)
        self.content_area.pack(side="right", fill="both", expand=True)

        self.build_sidebar()
        self.show_welcome_screen()

    # ui/main_window.py (всередині класу MainFrame)
    def build_sidebar(self):
        user_info = ctk.CTkLabel(self.sidebar, text=f"{self.user['повне_імя']}\n({self.role})",
                                    font=ctk.CTkFont(weight="bold"))
        user_info.pack(pady=20, padx=10)

        # Передача callback-функцій кнопкам
        if self.role == "Менеджер":
            self.add_menu_btn("Клієнти", lambda: self.show_page(ClientsPage))
            # Динамічні кнопки залежно від ролі
            if self.role == "Менеджер":
                self.add_menu_btn("Клієнти", lambda: self.show_page(ClientsPage))
                self.add_menu_btn("Замовлення", lambda: self.show_page(OrdersPage))  # <--- ОНОВЛЕНО
            elif self.role == "Майстер виробництва":
                self.add_menu_btn("Виробничі завдання", lambda: self.show_welcome_screen())
            elif self.role == "Адміністратор":
                self.add_menu_btn("Клієнти", lambda: self.show_page(ClientsPage))
                self.add_menu_btn("Замовлення", lambda: self.show_page(OrdersPage))  # <--- ОНОВЛЕНО
                self.add_menu_btn("Довідники", lambda: self.show_page(DictionariesPage))
                self.add_menu_btn("Звіти", lambda: self.show_welcome_screen())
                self.add_menu_btn("Користувачі", lambda: self.show_welcome_screen())
        elif self.role == "Майстер виробництва":
            self.add_menu_btn("Виробничі завдання", lambda: self.show_welcome_screen())
        elif self.role == "Адміністратор":
            self.add_menu_btn("Клієнти", lambda: self.show_page(ClientsPage))
            # Динамічні кнопки залежно від ролі
            if self.role == "Менеджер":
                self.add_menu_btn("Клієнти", lambda: self.show_page(ClientsPage))
                self.add_menu_btn("Замовлення", lambda: self.show_page(OrdersPage))  # <--- ОНОВЛЕНО
            elif self.role == "Майстер виробництва":
                self.add_menu_btn("Виробничі завдання", lambda: self.show_welcome_screen())
            elif self.role == "Адміністратор":
                self.add_menu_btn("Клієнти", lambda: self.show_page(ClientsPage))
                self.add_menu_btn("Замовлення", lambda: self.show_page(OrdersPage))  # <--- ОНОВЛЕНО
                self.add_menu_btn("Довідники", lambda: self.show_page(DictionariesPage))
                self.add_menu_btn("Звіти", lambda: self.show_welcome_screen())
                self.add_menu_btn("Користувачі", lambda: self.show_welcome_screen())
            self.add_menu_btn("Довідники", lambda: self.show_page(DictionariesPage))
            self.add_menu_btn("Звіти", lambda: self.show_welcome_screen())
            self.add_menu_btn("Користувачі", lambda: self.show_welcome_screen())

        ctk.CTkLabel(self.sidebar, text="").pack(expand=True)
        logout_btn = ctk.CTkButton(self.sidebar, text="Вийти", fg_color="red", hover_color="darkred",
                                   command=self.perform_logout)
        logout_btn.pack(pady=20, padx=10)

    def add_menu_btn(self, text, command=None):
        btn = ctk.CTkButton(self.sidebar, text=text, fg_color="transparent", border_width=1,
                            text_color=("gray10", "gray90"), command=command)
        btn.pack(pady=5, padx=10, fill="x")

    def show_page(self, page_class):
        # Очищуємо контентну область
        for widget in self.content_area.winfo_children():
            widget.destroy()
        # Ініціалізуємо та розміщуємо нову сторінку
        page = page_class(self.content_area)
        page.pack(fill="both", expand=True)

    def show_welcome_screen(self):
        ctk.CTkLabel(self.content_area, text=f"Вітаємо у системі, {self.user['повне_імя']}!",
                     font=ctk.CTkFont(size=20)).pack(expand=True)

    def perform_logout(self):
        Session.logout()
        self.on_logout()