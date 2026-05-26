# utils/auth.py
import hashlib
from db.manager import DBManager

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate(login, password):
    hashed_pwd = hash_password(password)
    with DBManager() as cursor:
        cursor.execute(
            "SELECT * FROM ПРАЦІВНИК WHERE логін = ? AND пароль_хеш = ?",
            (login, hashed_pwd)
        )
        user = cursor.fetchone()
        return dict(user) if user else None