# build.py
import PyInstaller.__main__
import os
import shutil
from config import BASE_DIR

print("=== Розпочинається процес зведення проекту за допомогою PyInstaller ===")

# Формуємо параметри для PyInstaller
args = [
    'main.py',                         # Точка входу
    '--onefile',                       # Зібрати в один виконуваний файл
    '--noconsole',                     # Приховати консольне вікно (залишити тільки GUI)
    f'--name=MetalConstructionOrderSystem', # Назва готового файлу
    '--collect-all=customtkinter',     # Автоматично зібрати всі асети та теми CustomTkinter
    '--clean'                          # Очистити кеш перед збіркою
]

# Запуск компілятора
PyInstaller.__main__.run(args)

# Створюємо чисті папки для користувача поруч із майбутнім .exe файлом
dist_dir = os.path.join(BASE_DIR, "dist")
os.makedirs(os.path.join(dist_dir, "db"), exist_ok=True)
os.makedirs(os.path.join(dist_dir, "reports"), exist_ok=True)

print("\n=== Збірка успішно завершена! ===")
print("Виконуваний файл та робоче оточення створено у папці: dist/")
print("Перенесіть папку 'dist' на будь-який комп'ютер для тестування застосунку.")