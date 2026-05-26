# main.py
import customtkinter as ctk
import os
from config import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, UI_APPEARANCE_MODE, UI_THEME, DB_PATH
from db.create_tables import create_all_tables
from db.seeds import seed_initial_data


def init_database():
    # Створюємо директорію db, якщо вона раптом відсутня
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    create_all_tables()
    seed_initial_data()


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        # ... (ваш попередній код з Фази 1 залишається без змін) ...
        self.title(APP_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        ctk.set_appearance_mode(UI_APPEARANCE_MODE)
        ctk.set_default_color_theme(UI_THEME)

        self.label = ctk.CTkLabel(
            self,
            text="База даних успішно ініціалізована та підключена!",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.label.pack(expand=True)


if __name__ == "__main__":
    init_database()  # Виклик ініціалізації БД
    app = App()
    app.mainloop()