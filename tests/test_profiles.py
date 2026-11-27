from nutrition.evaluator import PlateEvaluation
from nutrition.profiles import BALANCED, DEFICIT, GAIN, evaluate_profile_alerts

# CP-05: plato de 700 kcal y 20 g de proteína
TOTALS = {"calories": 700, "protein": 20, "carbs": 80, "fat": 30}
PLATE = PlateEvaluation(30, 20, 50, 70, "")


def levels(alerts):
    return [a.level for a in alerts]


def test_cp05_deficit_alerts_calories():
    alerts = evaluate_profile_alerts(DEFICIT, TOTALS, PLATE)
    assert any("600 kcal" in a.message for a in alerts)
    assert any("45%" in a.message for a in alerts)


def test_cp05_gain_alerts_low_protein():
    alerts = evaluate_profile_alerts(GAIN, TOTALS, PLATE)
    assert any("Proteína baja" in a.message for a in alerts)
    assert len(alerts) == 1  # 700 kcal no dispara la alerta de calorías bajas


def test_balanced_ok():
    plate = PlateEvaluation(50, 25, 25, 100, "")
    assert levels(evaluate_profile_alerts(BALANCED, TOTALS, plate)) == ["ok"]


def test_balanced_group_over_60_and_low_veggies():
    plate = PlateEvaluation(10, 20, 70, 20, "")
    alerts = evaluate_profile_alerts(BALANCED, TOTALS, plate)
    assert "warning" in levels(alerts)
    assert "danger" in levels(alerts)


def test_gain_ok():
    totals = {"calories": 650, "protein": 45, "carbs": 60, "fat": 20}
    assert levels(evaluate_profile_alerts(GAIN, totals, PLATE)) == ["ok"]
