from nutrition.calculator import calculate_nutrition, load_food_db
from nutrition.evaluator import evaluate_healthy_plate

DB = load_food_db()


def test_balanced_plate_scores_100():
    items, _ = calculate_nutrition([("broccoli", 200), ("chicken", 100), ("rice", 100)], DB)
    result = evaluate_healthy_plate(items)
    assert (result.veggies_pct, result.protein_pct, result.carbs_pct) == (50, 25, 25)
    assert result.score == 100


def test_cp04_plate_without_vegetables():
    items, _ = calculate_nutrition([("rice", 280), ("chicken", 120)], DB)
    result = evaluate_healthy_plate(items)
    assert result.veggies_pct == 0
    assert result.carbs_pct == 70
    assert result.score < 50
    assert "verduras" in result.feedback


def test_percentages_sum_100():
    items, _ = calculate_nutrition([("apple", 35), ("beef", 120), ("pasta", 95)], DB)
    result = evaluate_healthy_plate(items)
    assert round(result.veggies_pct + result.protein_pct + result.carbs_pct) == 100


def test_empty_plate():
    result = evaluate_healthy_plate([])
    assert result.score == 0
