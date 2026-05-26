# ui/login_window.py
import customtkinter as ctk
from utils.auth import authenticate
from models.session import Session


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login_success):
        super().__init__(master)
        self.on_login_success = on_login_success

        self.title_label = ctk.CTkLabel(self, text="Авторизація", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(40, 20))

        self.login_entry = ctk.CTkEntry(self, placeholder_text="Логін", width=200)
        self.login_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(self, placeholder_text="Пароль", show="*", width=200)
        self.password_entry.pack(pady=10)

        self.error_label = ctk.CTkLabel(self, text="", text_color="red")
        self.error_label.pack(pady=5)

        self.login_btn = ctk.CTkButton(self, text="Увійти", command=self.attempt_login)
        self.login_btn.pack(pady=20)

    def attempt_login(self):
        login = self.login_entry.get()
        pwd = self.password_entry.get()

        # Обробка порожніх полів (Для тесту T3.3)
        if not login or not pwd:
            self.error_label.configure(text="Заповніть усі поля!")
            return

        user = authenticate(login, pwd)
        if user:
            Session.login(user)
            self.on_login_success()
        else:
            self.error_label.configure(text="Невірний логін або пароль!")