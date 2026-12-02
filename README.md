# FITFOOD 🥗

Aplicación web local (Streamlit) que detecta los alimentos de un plato con `YOLOE-seg` (Ultralytics), estima los gramos, calcula calorías y macronutrientes, evalúa el balance del Plato Saludable y genera alertas según el perfil nutricional. Funciona 100% offline.

> ⚠️ **Aviso:** los valores son estimaciones con fines informativos y educativos. No reemplazan la orientación de un médico o nutricionista.

**Integrantes:** Andres Esteban Mesa Yepes, Juan Esteban Serna Grajales, David Muñoz.

## Instalación

Requiere Python 3.10 o superior.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install git+https://github.com/ultralytics/CLIP.git
python scripts/prepare_model.py
```

Los dos últimos comandos preparan el modelo (solo se hace una vez, con internet). Ver `data/README.md`.

## Ejecución

```bash
streamlit run src/app.py
```

## Pruebas

```bash
pytest -v
```

## Funcionalidades

- **Entrada:** cámara web o subida de imagen `.jpg`, `.jpeg`, `.png` de máximo 10 MB.
- **Segmentación:** YOLOE-seg en CPU con los 33 alimentos del catálogo. Si la foto no es un plato de comida (personas, objetos, paisajes, etc.) o la comida ocupa menos del 5% de la imagen, se muestra un error y no se analiza.
- **Gramos:** se reparten 400 g según el área de cada alimento. Cada alimento tiene un slider de 0 a 500 g (paso de 5 g).
- **Plato Saludable:** compara el plato con 50% vegetales/frutas, 25% proteínas y 25% carbohidratos. Cada grupo puede desviarse 15 puntos sin penalización; lo que pase de ahí se resta del puntaje (0 a 100).
- **Perfiles:**
  - Balanceado / Mantenimiento: alerta si un grupo supera el 60% o si los vegetales están por debajo del 15%.
  - Déficit calórico: alerta si el plato supera 600 kcal o si los carbohidratos pasan del 45%.
  - Ganancia muscular: alerta si la proteína es menor a 30 g o las calorías menores a 450 kcal.
- **Historial:** se guarda en `data/history.db` (SQLite). Solo se guardan datos numéricos, nunca imágenes. Se pueden eliminar registros o vaciar todo el historial.

Cambiar de perfil o mover un slider no vuelve a ejecutar el modelo: las detecciones quedan guardadas en `st.session_state`.

## Estructura

```text
scripts/prepare_model.py   # Prepara el modelo (una sola vez)
src/
├── app.py                 # Punto de entrada
├── vision/segmenter.py    # Validación de imagen e inferencia
├── nutrition/
│   ├── calculator.py      # Gramos y macros
│   ├── evaluator.py       # Plato Saludable
│   └── profiles.py        # Alertas por perfil
├── storage/history_repo.py
└── ui/
    ├── analyzer_view.py
    └── history_view.py
```

## Limitaciones conocidas

- El modelo reconoce los alimentos por su nombre, sin entrenamiento propio. Funciona mejor con fotos tomadas desde arriba, con buena luz y el plato ocupando casi toda la imagen. Algunos alimentos parecidos entre sí (por ejemplo cerdo y res) se pueden confundir; para eso están los sliders.
- Para agregar un alimento nuevo basta con añadirlo a `data/fitfood_db.json` y volver a ejecutar `python scripts/prepare_model.py`.
- Los gramos son una estimación por área; no se tiene en cuenta la altura de la comida. Por eso existen los sliders.
- La primera inferencia tarda más (unos 5 s) porque el modelo se carga en memoria; las siguientes son mucho más rápidas.
- No detecta ingredientes ocultos (salsas, aceites, sopas).
