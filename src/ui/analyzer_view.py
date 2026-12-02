import hashlib

import plotly.graph_objects as go
import streamlit as st

from nutrition.calculator import (MAX_GRAMS, STEP_GRAMS, calculate_nutrition, calculate_totals,
                                  estimate_grams, load_food_db)
from nutrition.evaluator import evaluate_healthy_plate
from nutrition.profiles import evaluate_profile_alerts
from storage.history_repo import build_meal_record, save_meal
from vision.segmenter import load_model, segment_plate, validate_image

ICONS = {"ok": "✅", "warning": "⚠️", "danger": "⛔"}


@st.cache_resource
def get_model():
    return load_model()


@st.cache_data
def get_food_db():
    return load_food_db()


def get_input_image():
    """Devuelve (nombre, bytes) de la cámara o del archivo subido."""
    cam_tab, upload_tab = st.tabs(["📷 Usar cámara", "📁 Subir imagen"])
    with cam_tab:
        st.caption("Enfoca únicamente el plato de comida. Si la cámara no aparece, "
                   "revisa los permisos del navegador o usa la pestaña «Subir imagen».")
        photo = st.camera_input("Toma una foto del plato")
    with upload_tab:
        file = st.file_uploader("Sube una imagen (.jpg, .jpeg, .png, máx. 10 MB)",
                                type=["jpg", "jpeg", "png"])

    if photo:
        return "camara.jpg", photo.getvalue()
    if file:
        return file.name, file.getvalue()
    return None, None


def run_analysis(name, data):
    """Ejecuta YOLO solo cuando llega una imagen nueva y guarda el resultado en sesión."""
    key = hashlib.md5(data).hexdigest()
    if st.session_state.get("image_key") == key:
        return True

    try:
        image = validate_image(name, data)
    except ValueError as e:
        st.error(str(e))
        return False

    try:
        model = get_model()
    except Exception as e:
        st.error(f"No se pudo cargar el modelo: {e}")
        return False

    with st.spinner("Analizando el plato..."):
        annotated, detections = segment_plate(model, image, get_food_db())

    st.session_state.image_key = key
    st.session_state.annotated = annotated
    st.session_state.detections = detections
    st.session_state.grams = estimate_grams(detections)
    return True


def show_donut(evaluation):
    fig = go.Figure(go.Pie(
        labels=["Vegetales/Frutas", "Proteínas", "Carbohidratos"],
        values=[evaluation.veggies_pct, evaluation.protein_pct, evaluation.carbs_pct],
        hole=0.5,
        marker_colors=["#4CAF50", "#E57373", "#FFB74D"],
        sort=False,
    ))
    fig.update_layout(height=320, margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig, use_container_width=True)


def render_analyzer(profile):
    food_db = get_food_db()
    name, data = get_input_image()

    if data is None:
        st.info("Captura o sube una foto de tu plato para comenzar.")
        return
    if not run_analysis(name, data):
        return

    detections = st.session_state.detections
    if not detections:
        st.error("❌ La imagen no es un plato de comida o no se reconoció ningún alimento. "
                 "Sube una foto donde el plato ocupe la mayor parte de la imagen, con buena luz.")
        return

    col_img, col_sliders = st.columns(2)
    col_img.image(st.session_state.annotated, caption="Plato segmentado")

    # Los sliders solo recalculan nutrición, no vuelven a ejecutar YOLO
    foods = []
    with col_sliders:
        st.subheader("Ajusta los gramos")
        for i, det in enumerate(detections):
            label = food_db.get(det.name, {}).get("nombre", det.name)
            grams = st.slider(f"{label} ({det.confidence:.0%})", 0, MAX_GRAMS,
                              value=int(st.session_state.grams[i]), step=STEP_GRAMS,
                              key=f"g_{st.session_state.image_key}_{i}")
            foods.append((det.name, grams))

    items, missing = calculate_nutrition(foods, food_db)
    for m in missing:
        st.warning(f"«{m}» no tiene datos nutricionales y no se incluyó en el cálculo.")

    totals = calculate_totals(items)
    evaluation = evaluate_healthy_plate(items)

    st.subheader("Desglose nutricional")
    st.dataframe([{
        "Alimento": food_db[i.name]["nombre"], "Gramos": i.grams, "Kcal": i.calories,
        "Proteína (g)": i.protein_g, "Carbohidratos (g)": i.carbs_g, "Grasa (g)": i.fat_g,
    } for i in items], use_container_width=True, hide_index=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Calorías", f"{totals['calories']} kcal")
    c2.metric("Proteína", f"{totals['protein']} g")
    c3.metric("Carbohidratos", f"{totals['carbs']} g")
    c4.metric("Grasa", f"{totals['fat']} g")

    col_plate, col_alerts = st.columns(2)
    with col_plate:
        st.subheader("Balance del Plato Saludable")
        show_donut(evaluation)
        st.metric("Puntaje del plato", f"{evaluation.score}/100")
        st.write(evaluation.feedback)

    with col_alerts:
        st.subheader(f"Alertas: {profile}")
        for alert in evaluate_profile_alerts(profile, totals, evaluation):
            text = f"{ICONS[alert.level]} {alert.message}"
            if alert.level == "ok":
                st.success(text)
            elif alert.level == "warning":
                st.warning(text)
            else:
                st.error(text)

    if st.button("💾 Guardar en historial", disabled=not items):
        try:
            save_meal(build_meal_record(profile, items, totals, evaluation))
            st.success("Comida guardada en el historial.")
        except Exception:
            st.error("No se pudo guardar en el historial. Tus resultados siguen en pantalla.")
