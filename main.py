# main.py
import customtkinter as ctk
import os
from config import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, UI_APPEARANCE_MODE, UI_THEME, DB_PATH
from db.create_tables import create_all_tables
from db.seeds import seed_initial_data
from ui.login_window import LoginFrame
from ui.main_window import MainFrame


def init_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    create_all_tables()
    seed_initial_data()


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        ctk.set_appearance_mode(UI_APPEARANCE_MODE)
        ctk.set_default_color_theme(UI_THEME)

        self.current_frame = None
        self.show_login_screen()

    def switch_frame(self, frame_class, **kwargs):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame_class(self, **kwargs)
        self.current_frame.pack(fill="both", expand=True)

    def show_login_screen(self):
        self.switch_frame(LoginFrame, on_login_success=self.show_main_screen)

    def show_main_screen(self):
        self.switch_frame(MainFrame, on_logout=self.show_login_screen)


if __name__ == "__main__":
    init_database()
    app = App()
    app.mainloop()