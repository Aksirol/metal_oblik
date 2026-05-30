# db/seed_demo.py
# ---------------------------------------------------------------------------
# Великий демонстраційний набір даних для захисту.
# Наповнює БД реалістичними клієнтами, працівниками, замовленнями,
# позиціями, витратами матеріалів та виробничими завданнями.
# Усі дати — у межах 2026 року.
#
# Запуск:  python -m db.seed_demo
# Або з коду:  from db.seed_demo import seed_demo_data; seed_demo_data()
# ---------------------------------------------------------------------------
import random
from datetime import date, timedelta

from db.manager import DBManager
from db.seeds import seed_initial_data

# Фіксований seed → дані відтворюються однаково при кожному запуску
random.seed(2026)

STEEL_DENSITY = 7850.0  # кг/м3 — та сама константа, що й у формі замовлення

# Статуси (id призначаються базовим seed_initial_data у цьому порядку)
ST_NEW, ST_WORK, ST_DONE, ST_CANCEL = 1, 2, 3, 4

# Ціни за кг типів конструкцій (відповідають seed_initial_data)
TYPE_PRICE = {1: 150.0, 2: 120.0, 3: 130.0, 4: 110.0, 5: 180.0}

# Реалістичні діапазони габаритів за типом конструкції: (Д, Ш, В)
TYPE_DIMS = {
    1: ((9.0, 18.0), (0.25, 0.40), (0.015, 0.025)),   # Ферма
    2: ((3.0, 8.0),  (0.30, 0.50), (0.015, 0.025)),   # Колона
    3: ((6.0, 12.0), (0.20, 0.30), (0.012, 0.020)),   # Балка
    4: ((2.0, 5.0),  (0.08, 0.15), (0.008, 0.012)),   # Зв'язок
    5: ((2.5, 4.0),  (1.00, 1.50), (0.040, 0.060)),   # Сходи
}

# Які матеріали (прокат) йдуть на який тип конструкції — за назвою.
# id підбираються динамічно після вставки матеріалів, тож працює
# незалежно від порядку. Кожен тип використовує доречний прокат.
TYPE_MATERIAL_NAMES = {
    1: ["Кутник 50х50х5", "Швелер №20", "Двотавр 30Б1"],          # Ферма
    2: ["Труба профільна 100х100х4", "Двотавр 30Б1", "Швелер №20"],  # Колона
    3: ["Труба профільна 100х100х4", "Двотавр 30Б1"],              # Балка
    4: ["Кутник 50х50х5", "Арматура А500С d12"],                  # Зв'язок
    5: ["Сталь 3ПС (Лист 10мм)", "Лист рифлений 4мм"],            # Сходи
}

# Реалістичні замовники — підприємства будівельної та промислової галузі
CLIENTS = [
    ("ТОВ «Львівбуд-Інвест»", "+380322561847", "office@lvivbud.ua", "м. Львів, вул. Городоцька, 174"),
    ("ПрАТ «Київметалконструкція»", "+380442908135", "info@kmk.com.ua", "м. Київ, просп. Перемоги, 67"),
    ("ТОВ «Захід-Агробуд»", "+380342554019", "zahidagro@ukr.net", "м. Івано-Франківськ, вул. Промислова, 8"),
    ("ДП «Тернопільський елеватор»", "+380352432776", "elevator.te@gmail.com", "м. Тернопіль, вул. Об'їзна, 23"),
    ("ТОВ «Стальпром-Захід»", "+380322701562", "sales@stalprom.ua", "м. Львів, вул. Шевченка, 315"),
    ("ПП «Будмонтаж-Сервіс»", "+380677341290", "budmontazh@i.ua", "м. Дрогобич, вул. Стрийська, 41"),
    ("ТОВ «Карпати-Цемент»", "+380312445618", "office@karpaty-cement.ua", "м. Ужгород, вул. Заводська, 12"),
    ("АТ «Рівнеазот»", "+380362639047", "build@rivneazot.com", "м. Рівне, вул. Промислова, 1"),
    ("ТОВ «Волинь-Логістик»", "+380332782134", "logistic.vl@ukr.net", "м. Луцьк, вул. Рівненська, 76"),
    ("ПрАТ «Галичина-Птахокомплекс»", "+380322890456", "complex@galychyna-ptah.ua", "с. Раделичі, Львівська обл."),
    ("ТОВ «Метизний завод №3»", "+380442176083", "zavod3@metiz.kiev.ua", "м. Київ, вул. Будіндустрії, 5"),
    ("ДП «Хмельницькзалізобетон»", "+380382651927", "zalizobeton@ukr.net", "м. Хмельницький, вул. Заводська, 18"),
    ("ТОВ «Поділля-Ангар»", "+380432558714", "angar.podillya@gmail.com", "м. Вінниця, вул. Київська, 204"),
    ("ПП «Спецсталь-Монтаж»", "+380505671238", "specstal@i.ua", "м. Львів, вул. Зелена, 251"),
    ("ТОВ «Захід-ТеплоЕнерго»", "+380322334907", "teplo@zte.lviv.ua", "м. Львів, вул. Личаківська, 132"),
    ("АТ «Бескид-Деревообробка»", "+380312667845", "bdo@beskyd.com.ua", "м. Сколе, вул. Лісова, 9"),
]

# Додаткові працівники (база вже містить admin / manager / master).
# логін має UNIQUE-обмеження → INSERT OR IGNORE безпечний при повторному запуску.
import hashlib
def _h(p):
    return hashlib.sha256(p.encode()).hexdigest()

EXTRA_WORKERS = [
    ("Олег Менеджер Коваль", "Менеджер", "+380671112233", "o.koval", _h("manager123")),
    ("Марія Сидоренко", "Менеджер", "+380671112234", "m.sydorenko", _h("manager123")),
    ("Андрій Бойко", "Майстер виробництва", "+380671112235", "a.boyko", _h("master123")),
    ("Василь Ткаченко", "Майстер виробництва", "+380671112236", "v.tkachenko", _h("master123")),
    ("Степан Мельник", "Майстер виробництва", "+380671112237", "s.melnyk", _h("master123")),
    ("Ігор Шевчук", "Майстер виробництва", "+380671112238", "i.shevchuk", _h("master123")),
]

# Додаткові матеріали (для багатшого звіту витрат)
EXTRA_MATERIALS = [
    ("Швелер №20", 47.00, 950.00),
    ("Двотавр 30Б1", 52.50, 1100.00),
    ("Арматура А500С d12", 38.00, 2200.00),
    ("Лист рифлений 4мм", 49.00, 600.00),
]

NOTES = [
    "Створено автоматично при оформленні замовлення",
    "Особливі вимоги до антикорозійного покриття",
    "Гарячецинкове оцинкування після зварювання",
    "Контроль зварних швів ультразвуком",
    "Прискорене виготовлення за домовленістю",
    "Маркування деталей згідно специфікації замовника",
]


def _rnd_round(lo, hi, ndigits):
    return round(random.uniform(lo, hi), ndigits)


def _make_position(order_id):
    """Генерує одну реалістичну позицію з коректним розрахунком маси та вартості."""
    type_id = random.randint(1, 5)
    (lr, wr, hr) = TYPE_DIMS[type_id]
    L = _rnd_round(*lr, 2)
    W = _rnd_round(*wr, 3)
    H = _rnd_round(*hr, 3)
    qty = random.randint(1, 8)

    mass = round(L * W * H * STEEL_DENSITY * qty, 2)
    cost = round(mass * TYPE_PRICE[type_id], 2)
    return {
        "type_id": type_id, "qty": qty,
        "L": L, "W": W, "H": H,
        "mass": mass, "cost": cost,
    }


def _pick_status(created: date):
    """Розподіл статусів залежно від місяця створення (реалістична картина)."""
    m = created.month
    r = random.random()
    if m <= 2:        # січень–лютий: переважно виконані
        if r < 0.80: return ST_DONE
        if r < 0.95: return ST_WORK
        return ST_CANCEL
    if m <= 4:        # березень–квітень: суміш
        if r < 0.40: return ST_DONE
        if r < 0.85: return ST_WORK
        if r < 0.95: return ST_NEW
        return ST_CANCEL
    # травень: нові та в роботі
    if r < 0.50: return ST_NEW
    if r < 0.90: return ST_WORK
    return ST_DONE


def seed_demo_data(num_orders: int = 42):
    """Повне наповнення демо-даними. Безпечно перезапускати."""
    # 1. Гарантуємо наявність базових довідників і користувачів
    seed_initial_data()

    with DBManager() as cursor:
        # 2. Очищення транзакційних таблиць (з урахуванням зовнішніх ключів)
        cursor.execute("DELETE FROM ВИКОРИСТАННЯ_МАТЕРІАЛУ")
        cursor.execute("DELETE FROM ВИРОБНИЧЕ_ЗАВДАННЯ")
        cursor.execute("DELETE FROM ПОЗИЦІЯ_ЗАМОВЛЕННЯ")
        cursor.execute("DELETE FROM ЗАМОВЛЕННЯ")
        cursor.execute("DELETE FROM КЛІЄНТ")
        cursor.execute("""
            DELETE FROM sqlite_sequence
            WHERE name IN ('КЛІЄНТ','ЗАМОВЛЕННЯ','ПОЗИЦІЯ_ЗАМОВЛЕННЯ',
                           'ВИКОРИСТАННЯ_МАТЕРІАЛУ','ВИРОБНИЧЕ_ЗАВДАННЯ')
        """)

        # 3. Додаткові працівники та матеріали
        cursor.executemany(
            "INSERT OR IGNORE INTO ПРАЦІВНИК (повне_імя, посада, телефон, логін, пароль_хеш) "
            "VALUES (?, ?, ?, ?, ?)", EXTRA_WORKERS
        )
        cursor.execute("SELECT COUNT(*) FROM МАТЕРІАЛ")
        if cursor.fetchone()[0] <= 3:  # додаємо лише якщо ще немає
            cursor.executemany(
                "INSERT INTO МАТЕРІАЛ (назва, ціна_за_кг, залишок_кг) VALUES (?, ?, ?)",
                EXTRA_MATERIALS
            )

        # 4. Клієнти
        cursor.executemany(
            "INSERT INTO КЛІЄНТ (повна_назва, телефон, email, адреса) VALUES (?, ?, ?, ?)",
            CLIENTS
        )
        cursor.execute("SELECT id FROM КЛІЄНТ")
        client_ids = [row[0] for row in cursor.fetchall()]

        # Списки доступних матеріалів та майстрів
        cursor.execute("SELECT id, назва FROM МАТЕРІАЛ")
        mat_rows = cursor.fetchall()
        material_ids = [row[0] for row in mat_rows]
        material_by_name = {row[1]: row[0] for row in mat_rows}
        cursor.execute("SELECT id FROM ПРАЦІВНИК WHERE посада = 'Майстер виробництва'")
        master_ids = [row[0] for row in cursor.fetchall()]

        # 5. Замовлення з позиціями, витратами матеріалів та завданнями
        start = date(2026, 1, 8)
        end = date(2026, 5, 28)
        span_days = (end - start).days

        orders_created = 0
        positions_created = 0

        for _ in range(num_orders):
            created = start + timedelta(days=random.randint(0, span_days))
            status_id = _pick_status(created)
            deadline = created + timedelta(days=random.randint(20, 90))
            is_urgent = 1 if random.random() < 0.22 else 0

            # Позиції
            positions = [_make_position(None) for _ in range(random.randint(1, 4))]
            total_cost = round(sum(p["cost"] for p in positions), 2)

            cursor.execute(
                "INSERT INTO ЗАМОВЛЕННЯ "
                "(клієнт_id, статус_id, дата_створення, дедлайн, термінове, загальна_вартість) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (random.choice(client_ids), status_id,
                 created.isoformat(), deadline.isoformat(), is_urgent, total_cost)
            )
            order_id = cursor.lastrowid
            orders_created += 1

            for p in positions:
                cursor.execute(
                    "INSERT INTO ПОЗИЦІЯ_ЗАМОВЛЕННЯ "
                    "(замовлення_id, тип_конструкції_id, кількість, довжина_м, ширина_м, висота_м, маса_кг, вартість) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (order_id, p["type_id"], p["qty"], p["L"], p["W"], p["H"], p["mass"], p["cost"])
                )
                pos_id = cursor.lastrowid
                positions_created += 1

                # Витрати матеріалу: доречний прокат за типом конструкції
                candidates = [material_by_name[n] for n in TYPE_MATERIAL_NAMES.get(p["type_id"], [])
                              if n in material_by_name]
                mat_id = random.choice(candidates) if candidates else material_ids[0]
                # 2–8% запасу на обрізки/відходи
                used_kg = round(p["mass"] * random.uniform(1.02, 1.08), 2)
                cursor.execute(
                    "INSERT INTO ВИКОРИСТАННЯ_МАТЕРІАЛУ (позиція_id, матеріал_id, кількість_кг) "
                    "VALUES (?, ?, ?)",
                    (pos_id, mat_id, used_kg)
                )

            # Виробниче завдання (узгоджене зі статусом замовлення)
            if status_id == ST_DONE:
                worker_id = random.choice(master_ids)
                task_status = ST_DONE
                # завершено за 0–12 днів до дедлайну
                fact = deadline - timedelta(days=random.randint(0, 12))
                fact_str = fact.isoformat()
                note = random.choice(NOTES)
            elif status_id == ST_WORK:
                worker_id = random.choice(master_ids)
                task_status = ST_WORK
                fact_str = None
                note = random.choice(NOTES)
            elif status_id == ST_CANCEL:
                worker_id = random.choice(master_ids) if random.random() < 0.5 else None
                task_status = ST_CANCEL
                fact_str = None
                note = "Замовлення скасовано клієнтом"
            else:  # ST_NEW
                worker_id = None
                task_status = ST_NEW
                fact_str = None
                note = NOTES[0]

            cursor.execute(
                "INSERT INTO ВИРОБНИЧЕ_ЗАВДАННЯ "
                "(замовлення_id, працівник_id, статус_id, планова_дата, фактична_дата, примітки) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (order_id, worker_id, task_status, deadline.isoformat(), fact_str, note)
            )

    print("=== Демонстраційні дані успішно створено ===")
    print(f"  Клієнтів:            {len(CLIENTS)}")
    print(f"  Замовлень:           {orders_created}")
    print(f"  Позицій конструкцій: {positions_created}")
    print(f"  Період дат:          2026-01-08 .. 2026-05-28")
    print("  Логіни для входу:    admin / manager / master  (паролі: *123)")


if __name__ == "__main__":
    import os
    from config import DB_PATH
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    # Гарантуємо, що таблиці існують
    from db.create_tables import create_all_tables
    create_all_tables()
    seed_demo_data()