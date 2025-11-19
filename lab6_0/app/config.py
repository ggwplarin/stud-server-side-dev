from __future__ import annotations

from pathlib import Path

# Путь к SQLite-базе
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "db.sqlite3"

# JWT-настройки (для учебного проекта)
JWT_SECRET = "change_me_in_real_project"
JWT_ALG = "HS256"
JWT_TTL_SECONDS = 3600  # 1 час


