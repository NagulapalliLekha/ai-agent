import sqlite3
from pathlib import Path

DB_DIR = Path(__file__).parent.parent / "data"
DB_DIR.mkdir(exist_ok=True)   # 👈 ensures folder exists

DB_PATH = DB_DIR / "memory.db"