# main.py
import customtkinter as ctk
from config import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, UI_APPEARANCE_MODE, UI_THEME


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Налаштування головного вікна
        self.title(APP_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        # Застосування налаштувань теми
        ctk.set_appearance_mode(UI_APPEARANCE_MODE)
        ctk.set_default_color_theme(UI_THEME)

        # Заглушка головного вікна
        self.label = ctk.CTkLabel(
            self,
            text="Головне вікно: Система обліку замовлень готова до розробки!",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.label.pack(expand=True)


if __name__ == "__main__":
    app = App()
    app.mainloop()