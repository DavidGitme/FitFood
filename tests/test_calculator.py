from nutrition.calculator import (calculate_food, calculate_nutrition, calculate_totals,
                                  estimate_grams, load_food_db)
from vision.segmenter import DetectedFood

DB = load_food_db()


def test_catalog_has_25_to_35_foods_with_all_fields():
    assert 25 <= len(DB) <= 35
    for food in DB.values():
        assert {"nombre", "calories", "protein", "carbs", "fat", "category"} <= food.keys()
        assert food["category"] in ("vegetales_frutas", "proteinas", "carbohidratos")


def test_estimate_grams_uses_400g_proportional_to_area():
    detections = [
        DetectedFood("rice", 0.9, 300, "carbohidratos"),
        DetectedFood("chicken", 0.9, 100, "proteinas"),
    ]
    assert estimate_grams(detections) == [300, 100]


def test_estimate_grams_empty():
    assert estimate_grams([]) == []


def test_cp03_slider_doubles_only_chicken():
    before, _ = calculate_nutrition([("chicken", 100), ("rice", 150)], DB)
    after, _ = calculate_nutrition([("chicken", 200), ("rice", 150)], DB)

    assert after[0].calories == before[0].calories * 2
    assert after[0].protein_g == before[0].protein_g * 2
    assert after[1] == before[1]
    assert calculate_totals(after)["calories"] == after[0].calories + after[1].calories


def test_missing_food_is_skipped():
    items, missing = calculate_nutrition([("rice", 100), ("unicornio", 50)], DB)
    assert len(items) == 1
    assert missing == ["unicornio"]


def test_zero_grams():
    item = calculate_food("rice", 0, DB)
    assert item.calories == 0
