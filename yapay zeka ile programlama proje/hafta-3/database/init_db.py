from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "envanter.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


def veritabanini_baslat(db_path: Path = DB_PATH, schema_path: Path = SCHEMA_PATH) -> None:
    """SQLite veritabanını şema ve örnek verilerle oluşturur."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    sql_script = schema_path.read_text(encoding="utf-8")

    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)
        conn.commit()

    print(f"Veritabanı hazır: {db_path}")


if __name__ == "__main__":
    veritabanini_baslat()