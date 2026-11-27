import streamlit as st

from nutrition.profiles import PROFILES
from storage.history_repo import init_db
from ui.analyzer_view import render_analyzer
from ui.history_view import render_history

st.set_page_config(page_title="FITFOOD", page_icon="🥗", layout="wide")

try:
    init_db()
except Exception:
    st.error("No se pudo abrir la base de datos del historial.")

st.sidebar.title("🥗 FITFOOD")
profile = st.sidebar.radio("Perfil nutricional", PROFILES)
st.sidebar.info(
    "ℹ️ Los valores son estimaciones con fines informativos y educativos. "
    "No reemplazan la orientación de un médico o nutricionista."
)

tab_analyze, tab_history = st.tabs(["Analizar", "Historial"])
with tab_analyze:
    render_analyzer(profile)
with tab_history:
    render_history()
