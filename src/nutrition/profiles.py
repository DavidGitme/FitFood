from dataclasses import dataclass

BALANCED = "Balanceado / Mantenimiento"
DEFICIT = "Déficit calórico"
GAIN = "Ganancia muscular"
PROFILES = [BALANCED, DEFICIT, GAIN]


@dataclass
class ProfileAlert:
    profile: str
    level: str  # ok / warning / danger
    message: str


def evaluate_profile_alerts(profile, totals, evaluation):
    """Aplica las reglas RN-03 del perfil seleccionado."""
    alerts = []

    if profile == BALANCED:
        groups = {
            "vegetales/frutas": evaluation.veggies_pct,
            "proteínas": evaluation.protein_pct,
            "carbohidratos": evaluation.carbs_pct,
        }
        for group, value in groups.items():
            if value > 60:
                alerts.append(ProfileAlert(profile, "warning", f"El grupo {group} ocupa más del 60% del plato."))
        if evaluation.veggies_pct < 15:
            alerts.append(ProfileAlert(profile, "danger", "Faltan vegetales: ocupan menos del 15% del plato."))

    elif profile == DEFICIT:
        if totals["calories"] > 600:
            alerts.append(ProfileAlert(profile, "danger", f"El plato supera las 600 kcal ({totals['calories']} kcal)."))
        if evaluation.carbs_pct > 45:
            alerts.append(ProfileAlert(profile, "warning", "Los carbohidratos superan el 45% del plato."))

    elif profile == GAIN:
        if totals["protein"] < 30:
            alerts.append(ProfileAlert(profile, "danger", f"Proteína baja: {totals['protein']} g (mínimo 30 g)."))
        if totals["calories"] < 450:
            alerts.append(ProfileAlert(profile, "warning", f"Calorías bajas: {totals['calories']} kcal (mínimo 450 kcal)."))

    if not alerts:
        alerts.append(ProfileAlert(profile, "ok", "El plato cumple con tu perfil."))
    return alerts
