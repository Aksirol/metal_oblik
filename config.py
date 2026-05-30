# config.py
import os
import sys

# Інформація про застосунок
APP_NAME = "Система обліку замовлень металевих будівельних конструкцій"
APP_VERSION = "1.0.0"

# Визначення кореневої папки залежно від того, чи запущено скрипт, чи скомпільований .exe
if getattr(sys, 'frozen', False):
    # Якщо додаток запущений як скомпільований файл (.exe)
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Якщо додаток запущений у середовищі розробки WebStorm
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Шляхи до файлів (тепер вони завжди будуть відносними до місця запуску програми)
DB_PATH = os.path.join(BASE_DIR, "db", "metal_constructions.db")

# Налаштування UI (CustomTkinter)
UI_THEME = "dark-blue"
UI_APPEARANCE_MODE = "System"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700