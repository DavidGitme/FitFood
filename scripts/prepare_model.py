"""Prepara el modelo de FITFOOD (se ejecuta una sola vez, con internet).

Usa YOLOE de Ultralytics, que permite decirle al modelo qué clases buscar
con texto. Se le pasan todos los alimentos de data/fitfood_db.json y además
algunos objetos que NO son comida, para que el modelo no confunda una mano,
un celular o una persona con un alimento.

Uso, desde la raíz del proyecto:
    python scripts/prepare_model.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vision.segmenter import MODEL_PATH, NON_FOOD_CLASSES  # noqa: E402

DB_PATH = ROOT / "data" / "fitfood_db.json"
BASE_MODEL = "yoloe-11s-seg.pt"

# Descripción en inglés que entiende mejor el modelo para algunos alimentos.
# Si un alimento no está aquí, se usa su clave del JSON.
PROMPTS = {
    "chicken": "cooked chicken meat",
    "beef": "cooked beef steak",
    "pork": "cooked pork meat",
    "fish": "cooked fish fillet",
    "tuna": "canned tuna",
    "egg": "fried egg",
    "beans": "cooked red beans",
    "lentils": "cooked lentils",
    "rice": "white rice",
    "pasta": "pasta noodles",
    "potato": "cooked potato",
    "arepa": "arepa corn cake",
    "plantain": "fried sweet plantain",
    "cassava": "boiled cassava yuca",
    "corn": "corn on the cob",
    "salad": "green salad",
}


def main():
    from ultralytics import YOLO, settings
    settings.update({"sync": False})

    with open(DB_PATH, encoding="utf-8") as f:
        foods = list(json.load(f).keys())

    names = foods + NON_FOOD_CLASSES
    prompts = [PROMPTS.get(n, n) for n in names]

    model = YOLO(BASE_MODEL)
    model.set_classes(names, model.get_text_pe(prompts))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    model.save(str(MODEL_PATH))
    print(f"Modelo guardado en {MODEL_PATH} con {len(foods)} alimentos.")


if __name__ == "__main__":
    main()
