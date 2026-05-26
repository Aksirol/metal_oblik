# config.py
import os

# Інформація про застосунок
APP_NAME = "Система обліку замовлень металевих будівельних конструкцій"
APP_VERSION = "1.0.0"

# Шляхи до файлів
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "db", "metal_constructions.db")

# Налаштування UI (CustomTkinter)
UI_THEME = "dark-blue"         # Доступні: "blue", "green", "dark-blue"
UI_APPEARANCE_MODE = "System"  # Доступні: "Light", "Dark", "System"
# config.py (фрагмент)
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700