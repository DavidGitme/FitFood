import json

import streamlit as st

from storage.history_repo import clear_history, delete_meal, get_all_meals


def render_history():
    try:
        meals = get_all_meals()
    except Exception:
        st.error("No se pudo leer el historial.")
        return

    if not meals:
        st.info("Aún no tienes comidas guardadas.")
        return

    c1, c2 = st.columns(2)
    c1.metric("Calorías registradas", f"{round(sum(m.total_calories for m in meals), 1)} kcal")
    c2.metric("Proteína registrada", f"{round(sum(m.total_protein for m in meals), 1)} g")

    rows = []
    for m in meals:
        foods = json.loads(m.foods_json)
        rows.append({
            "ID": m.id,
            "Fecha": m.timestamp,
            "Perfil": m.profile,
            "Alimentos": ", ".join(f"{f['name']} ({f['grams']} g)" for f in foods),
            "Kcal": m.total_calories,
            "Proteína (g)": m.total_protein,
            "Carbohidratos (g)": m.total_carbs,
            "Grasa (g)": m.total_fat,
            "Puntaje": m.plate_score,
        })
    st.dataframe(rows, use_container_width=True, hide_index=True)

    col_del, col_clear = st.columns(2)
    with col_del:
        meal_id = st.selectbox("Registro a eliminar (ID)", [m.id for m in meals])
        if st.button("🗑️ Eliminar registro"):
            delete_meal(meal_id)
            st.rerun()
    with col_clear:
        if st.button("Vaciar historial"):
            clear_history()
            st.rerun()
