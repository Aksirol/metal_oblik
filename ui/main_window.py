# ui/main_window.py
import customtkinter as ctk
from models.session import Session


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

    def build_sidebar(self):
        user_info = ctk.CTkLabel(self.sidebar, text=f"{self.user['повне_імя']}\n({self.role})",
                                 font=ctk.CTkFont(weight="bold"))
        user_info.pack(pady=20, padx=10)

        # Динамічні кнопки залежно від ролі (Для тестів T3.4 та T3.5)
        if self.role == "Менеджер":
            self.add_menu_btn("Клієнти")
            self.add_menu_btn("Замовлення")
        elif self.role == "Майстер виробництва":
            self.add_menu_btn("Виробничі завдання")
        elif self.role == "Адміністратор":
            self.add_menu_btn("Клієнти")
            self.add_menu_btn("Замовлення")
            self.add_menu_btn("Довідники")
            self.add_menu_btn("Звіти")
            self.add_menu_btn("Користувачі")

        # Відступ перед кнопкою виходу
        ctk.CTkLabel(self.sidebar, text="").pack(expand=True)

        logout_btn = ctk.CTkButton(self.sidebar, text="Вийти", fg_color="red", hover_color="darkred",
                                   command=self.perform_logout)
        logout_btn.pack(pady=20, padx=10)

    def add_menu_btn(self, text):
        btn = ctk.CTkButton(self.sidebar, text=text, fg_color="transparent", border_width=1,
                            text_color=("gray10", "gray90"))
        btn.pack(pady=5, padx=10, fill="x")

    def show_welcome_screen(self):
        ctk.CTkLabel(self.content_area, text=f"Вітаємо у системі, {self.user['повне_імя']}!",
                     font=ctk.CTkFont(size=20)).pack(expand=True)

    def perform_logout(self):
        Session.logout()
        self.on_logout()