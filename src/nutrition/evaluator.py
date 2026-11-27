from dataclasses import dataclass

# Referencia del Plato Saludable (RN-02)
IDEAL = {"vegetales_frutas": 50, "proteinas": 25, "carbohidratos": 25}
TOLERANCE = 15

MESSAGES = {
    "vegetales_frutas": ("Agrega más verduras o frutas.", "Hay demasiadas verduras/frutas, agrega proteína o carbohidrato."),
    "proteinas": ("Agrega una porción de proteína.", "Reduce la porción de proteína."),
    "carbohidratos": ("Agrega una porción de carbohidrato.", "Reduce la porción de carbohidratos."),
}


@dataclass
class PlateEvaluation:
    veggies_pct: float
    protein_pct: float
    carbs_pct: float
    score: int
    feedback: str


def evaluate_healthy_plate(items):
    """Calcula los porcentajes en gramos de cada grupo y el puntaje del plato (0-100)."""
    total = sum(i.grams for i in items)
    if total == 0:
        return PlateEvaluation(0, 0, 0, 0, "No hay alimentos para evaluar.")

    pct = {}
    for category in IDEAL:
        grams = sum(i.grams for i in items if i.category == category)
        pct[category] = round(grams * 100 / total, 1)

    # Solo se penaliza lo que pasa de la tolerancia de 15 puntos
    penalty = 0
    tips = []
    for category, ideal in IDEAL.items():
        diff = pct[category] - ideal
        if abs(diff) > TOLERANCE:
            penalty += abs(diff) - TOLERANCE
            low_msg, high_msg = MESSAGES[category]
            tips.append(low_msg if diff < 0 else high_msg)

    score = max(0, round(100 - penalty))
    feedback = " ".join(tips) if tips else "¡Plato balanceado!"

    return PlateEvaluation(
        veggies_pct=pct["vegetales_frutas"],
        protein_pct=pct["proteinas"],
        carbs_pct=pct["carbohidratos"],
        score=score,
        feedback=feedback,
    )
