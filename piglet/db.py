import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "db.sqlite3"

_CREATE_THESES = """
CREATE TABLE IF NOT EXISTS theses (
    thesis_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    thesis_text TEXT NOT NULL
)
"""

# user_id + thesis_id — выборка и сортировка в get_theses, удаление в clear_theses
_CREATE_THESES_USER_INDEX = """
CREATE INDEX IF NOT EXISTS idx_theses_user_id_thesis_id
    ON theses (user_id, thesis_id)
"""


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(_CREATE_THESES)
        conn.execute(_CREATE_THESES_USER_INDEX)
        conn.commit()


def get_theses(user_id: int) -> list[str]:
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT thesis_text FROM theses WHERE user_id = ? ORDER BY thesis_id",
            (user_id,),
        ).fetchall()
    return [row[0] for row in rows]


def save_theses(user_id: int, theses: list[str]) -> None:
    if not theses:
        return
    with sqlite3.connect(DB_PATH) as conn:
        conn.executemany(
            "INSERT INTO theses (user_id, thesis_text) VALUES (?, ?)",
            [(user_id, text) for text in theses],
        )
        conn.commit()


def clear_theses(user_id: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("DELETE FROM theses WHERE user_id = ?", (user_id,))
        conn.commit()
        return cursor.rowcount
