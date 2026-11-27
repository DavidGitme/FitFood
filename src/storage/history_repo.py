import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "history.db"


@dataclass
class MealRecord:
    timestamp: str
    profile: str
    foods_json: str
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fat: float
    plate_score: int
    id: int = None


def build_meal_record(profile, items, totals, evaluation):
    """Arma el registro a guardar (solo datos numéricos, nunca la imagen)."""
    foods = [{"name": i.name, "grams": i.grams, "calories": i.calories} for i in items]
    return MealRecord(
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        profile=profile,
        foods_json=json.dumps(foods, ensure_ascii=False),
        total_calories=totals["calories"],
        total_protein=totals["protein"],
        total_carbs=totals["carbs"],
        total_fat=totals["fat"],
        plate_score=evaluation.score,
    )


def init_db(db_path=DB_PATH):
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS meals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                profile TEXT NOT NULL,
                foods_json TEXT NOT NULL,
                total_calories REAL,
                total_protein REAL,
                total_carbs REAL,
                total_fat REAL,
                plate_score INTEGER
            )
        """)


def save_meal(record, db_path=DB_PATH):
    # No se guardan registros vacíos
    if not json.loads(record.foods_json):
        raise ValueError("No hay alimentos para guardar.")

    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """INSERT INTO meals (timestamp, profile, foods_json, total_calories,
               total_protein, total_carbs, total_fat, plate_score)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (record.timestamp, record.profile, record.foods_json, record.total_calories,
             record.total_protein, record.total_carbs, record.total_fat, record.plate_score),
        )
        return cursor.lastrowid


def get_all_meals(db_path=DB_PATH):
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            """SELECT timestamp, profile, foods_json, total_calories, total_protein,
               total_carbs, total_fat, plate_score, id FROM meals ORDER BY id DESC"""
        ).fetchall()
    return [MealRecord(*row) for row in rows]


def delete_meal(meal_id, db_path=DB_PATH):
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM meals WHERE id = ?", (meal_id,))


def clear_history(db_path=DB_PATH):
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM meals")
