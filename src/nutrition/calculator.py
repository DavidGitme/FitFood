import json
from dataclasses import dataclass
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "fitfood_db.json"
PLATE_GRAMS = 400  # plato estándar de referencia (RN-01)
MAX_GRAMS = 500
STEP_GRAMS = 5


@dataclass
class FoodNutrition:
    name: str
    category: str
    grams: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float


def load_food_db(path=DB_PATH):
    """Carga el catálogo nutricional (valores por 100 g)."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def estimate_grams(detections):
    """Reparte los 400 g del plato según el área de cada alimento.

    Se redondea a múltiplos de 5 para que coincida con el paso del slider.
    """
    total_area = sum(d.area_px for d in detections)
    if total_area == 0:
        return []

    grams = []
    for d in detections:
        g = PLATE_GRAMS * d.area_px / total_area
        g = round(g / STEP_GRAMS) * STEP_GRAMS
        grams.append(min(g, MAX_GRAMS))
    return grams


def calculate_food(name, grams, food_db):
    """Calcula los macros de un alimento. Devuelve None si no está en el catálogo."""
    food = food_db.get(name)
    if food is None:
        return None

    factor = grams / 100
    return FoodNutrition(
        name=name,
        category=food["category"],
        grams=grams,
        calories=round(food["calories"] * factor, 1),
        protein_g=round(food["protein"] * factor, 1),
        carbs_g=round(food["carbs"] * factor, 1),
        fat_g=round(food["fat"] * factor, 1),
    )


def calculate_nutrition(foods, food_db):
    """Recibe una lista de (nombre, gramos) y devuelve (alimentos calculados, nombres sin datos)."""
    items = []
    missing = []
    for name, grams in foods:
        item = calculate_food(name, grams, food_db)
        if item is None:
            print(f"[FITFOOD] Advertencia: '{name}' no está en fitfood_db.json")
            missing.append(name)
        else:
            items.append(item)
    return items, missing


def calculate_totals(items):
    return {
        "grams": sum(i.grams for i in items),
        "calories": round(sum(i.calories for i in items), 1),
        "protein": round(sum(i.protein_g for i in items), 1),
        "carbs": round(sum(i.carbs_g for i in items), 1),
        "fat": round(sum(i.fat_g for i in items), 1),
    }
