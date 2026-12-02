# PLAN.md — FITFOOD

> **Etapa SDD:** 4. Planificación  
> **Propósito:** explicar cómo se implementarán los requisitos aprobados.

| Campo | Valor |
|---|---|
| Proyecto | FITFOOD |
| Versión | 1.0 |
| Responsable | Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales - David Muñoz |
| Fecha | 2026-11-26 |
| Estado | Borrador |

## 1. Objetivo del plan

Implementar una aplicación web local y 100% offline con Python 3.10+, Streamlit, `YOLOv8n-seg` (Ultralytics), OpenCV/Pillow, Plotly y SQLite que permita segmentar entre 25 y 35 alimentos comunes en un plato (mediante cámara web o subida de imagen de hasta 10 MB), estimar gramos proporcionalmente al área con ajuste manual mediante sliders (0–500 g, paso de 5 g), calcular calorías y macronutrientes desde `data/fitfood_db.json`, evaluar el balance del Plato Saludable (50% vegetales/frutas, 25% proteínas, 25% carbohidratos con puntaje de 0 a 100), emitir alertas según tres perfiles (Balanceado / Mantenimiento, Déficit calórico, Ganancia muscular) y persistir registros estructurados en `data/history.db` sin almacenar imágenes en disco.

## 2. Documentos de referencia

- `CONSTITUTION.md` — versión 1.0 (Aprobado)
- `PROJECT_SPEC.md` — versión 1.0 (Aprobado)
- Clarificaciones y decisiones aprobadas: tabla nutricional base en JSON estructurado e historial en SQLite; gráficos estandarizados con Plotly; límite máximo de 10 MB por imagen (`.jpg`, `.jpeg`, `.png`); sliders de 0 a 500 g en pasos de 5 g con recálculo individual sin alterar el resto ni re-ejecutar YOLO; proporciones del Plato Saludable calculadas en gramos normalizados al 100% con `plate_score` de 0 a 100; balance general independiente de las alertas por perfil; manejo controlado de cero detecciones sin guardar registros vacíos ni imágenes en disco; gobernanza compartida entre Andrés Mesa Yepes, Juan Esteban Serna Grajales y David Muñoz.

## 3. Tecnologías y dependencias

| Tecnología | Uso | Versión acordada |
|---|---|---|
| Python | Lenguaje principal de desarrollo | `>=3.10` |
| Ultralytics (`YOLOv8n-seg`) | Segmentación de instancias de alimentos en CPU | `>=8.2.0` |
| OpenCV (`opencv-python`) | Manipulación de imágenes y dibujado de máscaras/anotaciones | `>=4.9.0` |
| Pillow | Validación de integridad de imágenes y conversión en memoria | `>=10.0.0` |
| Streamlit | Interfaz web interactiva, cámara, subida de archivos y estado de sesión | `>=1.35.0` |
| Plotly | Gráfico de dona del Evaluador del Plato Saludable y visualización de métricas | `>=5.20.0` |
| SQLite3 | Persistencia local del historial de comidas (`data/history.db`) | Incluida en librería estándar de Python 3.10+ |
| JSON | Catálogo local de alimentos y valores nutricionales por 100 g (`data/fitfood_db.json`) | Incluida en librería estándar de Python 3.10+ |
| Pytest | Pruebas unitarias y de flujo automatizadas | `>=8.0.0` |

- **Dependencias adicionales:** `numpy` (manipulación numérica de máscaras, áreas en píxeles y cálculos nutricionales).
- **Justificación:** todas las librerías permiten ejecución 100% local en CPU sin servicios externos en tiempo de ejecución, cubren los requisitos funcionales y no funcionales (incluyendo menos de 4 segundos por análisis en portátil de referencia) y facilitan pruebas automatizadas con `pytest`.

## 4. Arquitectura técnica

- **Arquitectura:** arquitectura modular en capas (Presentación en `ui/`, Dominio/Servicios en `nutrition/`, Inferencia de Visión por Computadora en `vision/` y Persistencia en `storage/`), apoyada en `st.session_state` para gestión de estado en memoria.
- **Justificación:** evita mezclar lógica de Machine Learning, cálculos nutricionales o consultas SQL dentro de los componentes de Streamlit, facilita pruebas unitarias aisladas sobre funciones puras y permite actualizar pesos del modelo o el catálogo JSON sin acoplar la interfaz.
- **Componentes:**
  1. `src/vision/segmenter.py`: carga el modelo `YOLOv8n-seg`, ejecuta inferencia en memoria, filtra por umbral de confianza, calcula áreas en píxeles y genera la imagen anotada.
  2. `src/nutrition/calculator.py`: carga `data/fitfood_db.json`, estima gramos iniciales (base 400 g proporcional al área), aplica ajustes manuales de sliders (0–500 g, paso 5 g) y calcula calorías y macronutrientes.
  3. `src/nutrition/evaluator.py`: agrupa alimentos en vegetales/frutas, proteínas y carbohidratos, calcula porcentajes normalizados al 100% en gramos, genera el puntaje `plate_score` (0–100) y produce recomendaciones del balance general.
  4. `src/nutrition/profiles.py`: evalúa las reglas de los perfiles Balanceado / Mantenimiento, Déficit calórico y Ganancia muscular y devuelve alertas (`ok`/`warning`/`danger`) y sugerencias.
  5. `src/storage/history_repo.py`: inicializa SQLite (`data/history.db`) y ejecuta operaciones parametrizadas de guardar, consultar, eliminar registro o vaciar historial.
  6. `src/ui/analyzer_view.py`, `src/ui/history_view.py` y `src/app.py`: renderizan la aplicación en Streamlit, administran `st.session_state`, muestran el gráfico de dona en Plotly y orquestan las llamadas a los módulos inferiores.
- **Comunicación entre componentes:** `ui/` valida entrada básica, invoca `vision/segmenter.py` al cargar/capturar una imagen y guarda detecciones en `st.session_state`; luego invoca `nutrition/` (`calculator.py`, `evaluator.py`, `profiles.py`) pasando las detecciones y los gramos actuales (estimados o ajustados por slider) sin re-ejecutar YOLO al cambiar de perfil o mover un slider; finalmente, al guardar o consultar historial, `ui/` invoca `storage/history_repo.py`.

## 5. Estructura de carpetas

```text
FITFOOD/
├── CONSTITUTION.md
├── PROJECT_SPEC.md
├── PLAN.md
├── TASKS.md
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── models/
│   ├── fitfood_db.json
│   └── history.db
├── src/
│   ├── app.py
│   ├── vision/
│   │   └── segmenter.py
│   ├── nutrition/
│   │   ├── calculator.py
│   │   ├── evaluator.py
│   │   └── profiles.py
│   ├── storage/
│   │   └── history_repo.py
│   └── ui/
│       ├── analyzer_view.py
│       └── history_view.py
└── tests/
    ├── test_calculator.py
    ├── test_evaluator.py
    ├── test_profiles.py
    ├── test_history_repo.py
    └── test_vision_flow.py
```

Se mantiene la estructura definida en `PROJECT_SPEC.md` (con `data/models/`, `data/fitfood_db.json`, `data/history.db`, `src/vision/`, `src/nutrition/`, `src/storage/`, `src/ui/` y `tests/`) y se añade `test_vision_flow.py` dentro de `tests/` para cubrir explícitamente la prueba de flujo y el manejo de cero detecciones exigidos en `CONSTITUTION.md` y `PROJECT_SPEC.md`.

## 6. Módulos y responsabilidades

### Módulo 1 — vision (`src/vision/segmenter.py`)

- **Responsabilidad:** cargar localmente el modelo `YOLOv8n-seg`, ejecutar inferencia sobre una imagen en memoria sin persistir archivos de imagen, filtrar detecciones por umbral de confianza y devolver máscaras, imagen anotada y área en píxeles (`DetectedFood`).
- **Entradas:** imagen válida en memoria (`PIL.Image` o arreglo de imagen en memoria) y umbral de confianza (`conf_threshold`).
- **Procesamiento:** ejecución del modelo `YOLOv8n-seg` en CPU, filtrado por confianza, cálculo de área en píxeles por instancia segmentada, mapeo de categoría y renderizado de máscaras/etiquetas sobre copia de la imagen.
- **Salidas:** imagen anotada en memoria y lista de objetos/estructuras `DetectedFood` (`name`, `confidence`, `area_px`, `category`).
- **Requisitos relacionados:** RF-02, RNF-01, RNF-02.

### Módulo 2 — nutrition (`calculator.py`, `evaluator.py`, `profiles.py`)

- **Responsabilidad:** leer `data/fitfood_db.json` (25–35 alimentos), estimar gramos iniciales (referencia 400 g proporcional al área), calcular calorías y macronutrientes (`FoodNutrition`) aplicando ajustes manuales de sliders (0–500 g, paso 5 g), evaluar el balance general del Plato Saludable (`PlateEvaluation` con `plate_score` de 0 a 100) y generar alertas por perfil (`ProfileAlert`).
- **Entradas:** detecciones (`DetectedFood`), gramos ajustados manualmente (opcionales), catálogo nutricional (`data/fitfood_db.json`) y perfil seleccionado (Balanceado / Mantenimiento, Déficit calórico, Ganancia muscular).
- **Procesamiento:** reparto proporcional inicial sobre 400 g, actualización individual del ítem ajustado sin alterar otros alimentos ni re-ejecutar YOLO, cálculo de kcal/proteínas/carbohidratos/grasas por 100 g, normalización porcentual al 100% en gramos para vegetales/frutas, proteínas y carbohidratos, cálculo de puntaje 0–100 y evaluación de reglas `RN-01` a `RN-03`.
- **Salidas:** lista de `FoodNutrition`, totales nutricionales del plato, `PlateEvaluation` (porcentajes, `score` 0–100 y recomendación general) y lista de `ProfileAlert` (`ok`/`warning`/`danger`).
- **Requisitos relacionados:** RF-03, RF-04, RF-05, RNF-03.

### Módulo 3 — storage (`src/storage/history_repo.py`)

- **Responsabilidad:** administrar la base SQLite local (`data/history.db`) y persistir o consultar únicamente datos estructurados del historial (`MealRecord`) mediante consultas parametrizadas.
- **Entradas:** registros `MealRecord` (al guardar) o identificador de registro / acción de vaciado / consulta (al leer o eliminar).
- **Procesamiento:** creación segura de tabla si no existe (`init_db()`), inserción parametrizada (`save_meal()`), lectura ordenada (`get_all_meals()`), eliminación por ID (`delete_meal()`) y vaciado (`clear_history()`), sin tocar archivos de imagen.
- **Salidas:** confirmación de operación, lista de registros históricos o estado vacío controlado.
- **Requisitos relacionados:** RF-06, RNF-02, RNF-04.

### Módulo 4 — ui (`src/app.py`, `src/ui/analyzer_view.py`, `src/ui/history_view.py`)

- **Responsabilidad:** renderizar la interfaz web en Streamlit en español, gestionar entradas de cámara (`st.camera_input`) y carga de archivo (`.jpg`, `.jpeg`, `.png`, máx. 10 MB), mantener el estado en `st.session_state`, mostrar sliders (0–500 g, paso 5 g), gráfico de dona en Plotly, alertas por perfil, aviso informativo no médico y vistas de análisis e historial.
- **Entradas:** interacción del usuario (selección de perfil, captura/subida de imagen, movimiento de sliders, clic en guardar/eliminar/vaciar, cambio de vista).
- **Procesamiento:** validación de formato y tamaño (`<= 10 MB`), actualización reactiva en `st.session_state` al cambiar perfil o slider sin llamar a `vision`, renderizado de gráfico de dona en Plotly y tarjetas de alertas con ícono + texto.
- **Salidas:** vistas interactivas en Streamlit, mensajes de error o advertencia amigables y confirmaciones de historial.
- **Requisitos relacionados:** RF-01, RF-03, RF-04, RF-05, RF-06, RNF-01, RNF-03, RNF-05.

## 7. Flujo técnico

1. **Recepción de entrada:** el usuario selecciona el perfil activo en la barra lateral y captura un fotograma con `st.camera_input` o sube una imagen mediante `st.file_uploader`.
2. **Validación:** se verifica que el archivo tenga extensión `.jpg`, `.jpeg` o `.png`, tamaño `<= 10 MB` y que la imagen sea válida en memoria (o se muestra aviso amigable si la cámara no está disponible o el archivo es inválido).
3. **Procesamiento:** si hay imagen válida, se ejecuta `segment_plate()` con `YOLOv8n-seg` en memoria; si no hay detecciones, se muestra el mensaje informativo sin guardar en historial y se detiene el flujo nutricional.
4. **Integración:** `calculator.py` estima los gramos iniciales (base 400 g) y calcula macros desde `data/fitfood_db.json`; `evaluator.py` calcula proporciones en gramos y `plate_score` (0–100); `profiles.py` genera alertas para el perfil activo. Al mover un slider (0–500 g, paso 5 g) o cambiar de perfil, se recalculan `nutrition/` y `ui/` en `st.session_state` sin volver a ejecutar `vision/`.
5. **Presentación o almacenamiento:** se renderizan la imagen anotada, tabla con sliders, gráfico de dona en Plotly, balance general y alertas; opcionalmente, si hay detecciones válidas, `save_meal()` guarda el `MealRecord` en `data/history.db` sin guardar imágenes.

**Ejemplo FaceDetect:** seleccionar foto → validar → cargar → detectar → dibujar → visualizar → guardar.

## 8. Diseño de datos

| Dato | Tipo | Origen | Destino |
|---|---|---|---|
| Imagen de entrada / fotograma | `bytes` / `PIL.Image` / `ndarray` (en memoria) | `st.camera_input` o `st.file_uploader` (`.jpg`, `.jpeg`, `.png`, `<= 10 MB`) | `segmenter.py` (en RAM; nunca se guarda en disco ni se envía por red) |
| Catálogo nutricional (`fitfood_db.json`) | `JSON` (25–35 alimentos, valores por 100 g y categoría) | `data/fitfood_db.json` | `calculator.py` y `evaluator.py` |
| `DetectedFood` | `name: str`, `confidence: float`, `area_px: int`, `category: str` | `segmenter.py` | `st.session_state` y `calculator.py` |
| `FoodNutrition` | `name: str`, `category: str`, `grams: float`, `calories: float`, `protein_g: float`, `carbs_g: float`, `fat_g: float` | `calculator.py` (y sliders 0–500 g, paso 5 g) | `analyzer_view.py`, `evaluator.py` y `profiles.py` |
| `PlateEvaluation` | `veggies_pct: float`, `protein_pct: float`, `carbs_pct: float`, `score: int` (0–100), `feedback: str` | `evaluator.py` | `analyzer_view.py` (gráfico Plotly y balance general) y `MealRecord` |
| `ProfileAlert` | `profile: str`, `level: str` (`ok`/`warning`/`danger`), `message: str` | `profiles.py` | `analyzer_view.py` |
| `MealRecord` | `id: int`, `timestamp: str`, `profile: str`, `foods_json: str`, `total_calories: float`, `total_protein: float`, `total_carbs: float`, `total_fat: float`, `plate_score: int` | `analyzer_view.py` / `nutrition/` | `history_repo.py` (`data/history.db`) |

- **Persistencia:** `data/fitfood_db.json` como catálogo estructurado local y `data/history.db` (SQLite) para el historial local de comidas; sin almacenamiento de imágenes ni datos personales sensibles.
- **Validaciones:** extensión permitida (`.jpg`, `.jpeg`, `.png`), tamaño máximo de 10 MB, verificación de integridad de imagen, comprobación de detecciones no vacías antes de calcular proporciones o guardar en historial y consultas parametrizadas SQL (`?`) en `history_repo.py`.

## 9. Diseño de interfaz

- **Tipo:** Web local (Streamlit).
- **Pantallas:**
  1. **Vista de Análisis (`analyzer_view.py`):** barra lateral con selector de perfil (Balanceado / Mantenimiento, Déficit calórico, Ganancia muscular) y aviso visible de carácter informativo/educativo (no médico); pestañas de entrada (Usar cámara con recordatorio de enfocar solo el plato, y Subir imagen hasta 10 MB); panel de resultados con imagen segmentada, tabla de alimentos y sliders (0–500 g, paso 5 g), métricas totales (kcal, proteínas, carbohidratos, grasas), gráfico de dona en Plotly con balance general, sección separada de alertas del perfil y botón "Guardar en historial".
  2. **Vista de Historial (`history_view.py`):** tabla de registros guardados (fecha/hora, perfil, alimentos, gramos, calorías, macros y `plate_score`), resumen de calorías/proteínas, acciones para eliminar un registro individual o vaciar el historial y mensaje informativo cuando no hay registros.
- **Controles principales:** selector de perfil (`st.sidebar.selectbox` o `st.radio`), pestañas (`st.tabs`), `st.camera_input`, `st.file_uploader`, `st.slider` por alimento (0 a 500 g, paso de 5 g), gráfico de dona Plotly (`st.plotly_chart`), tarjetas de alerta con ícono + texto y botones de guardar/eliminar/vaciar.
- **Interacciones:** al cargar o capturar una imagen válida se ejecuta el análisis y se almacena en `st.session_state`; cambiar el perfil o mover un slider actualiza de inmediato (en `< 0.5 s`) los valores nutricionales, proporciones del plato y alertas sin re-ejecutar `YOLOv8n-seg`; guardar persiste en SQLite solo si existen detecciones válidas.

## 10. Fases de implementación

### Fase 1 — Preparación

- **Objetivo:** establecer la estructura de carpetas, dependencias, catálogo nutricional JSON y configuración de repositorio/gitignore.
- **Actividades:**
  - Crear estructura de carpetas (`data/models`, `src/vision`, `src/nutrition`, `src/storage`, `src/ui`, `tests`) y archivos base.
  - Definir `requirements.txt` y `.gitignore` (excluyendo entornos virtuales, `.db`/`.sqlite` y pesos `.pt` mayores a 50 MB).
  - Crear `data/fitfood_db.json` con 25 a 35 alimentos comunes, valores nutricionales por 100 g y categoría alimentaria.
- **Entregable:** esqueleto del proyecto, `requirements.txt`, `.gitignore` y `data/fitfood_db.json` listos.

### Fase 2 — Núcleo funcional

- **Objetivo:** implementar y probar de forma aislada la lógica de dominio (`nutrition`), persistencia (`storage`) e inferencia (`vision`).
- **Actividades:**
  - Implementar `calculator.py`, `evaluator.py` y `profiles.py` según `RN-01` a `RN-03`, con pruebas unitarias en `tests/test_calculator.py`, `tests/test_evaluator.py` y `tests/test_profiles.py`.
  - Implementar `history_repo.py` con SQLite parametrizado y pruebas en `tests/test_history_repo.py` usando BD temporal o en memoria.
  - Implementar `segmenter.py` con `YOLOv8n-seg` en CPU y prueba de flujo / cero detecciones en `tests/test_vision_flow.py`.
- **Entregable:** módulos `nutrition`, `storage` y `vision` funcionales y validados con `pytest`.

### Fase 3 — Interfaz e integración

- **Objetivo:** construir la interfaz en Streamlit y conectar `vision`, `nutrition` y `storage` mediante `st.session_state`.
- **Actividades:**
  - Implementar `analyzer_view.py`, `history_view.py` y `app.py` con aviso no médico, validación de 10 MB, cámara/archivo, sliders (0–500 g, paso 5 g), gráfico de dona en Plotly y alertas por perfil.
  - Verificar que cambiar de perfil o ajustar sliders no re-ejecute `YOLOv8n-seg` y que cero detecciones no guarde en historial.
- **Entregable:** aplicación web local ejecutable con `streamlit run src/app.py`.

### Fase 4 — Validación y entrega

- **Objetivo:** verificar criterios de aceptación, ejecución 100% offline y rendimiento en CPU, y completar la documentación.
- **Actividades:**
  - Ejecutar suite de pruebas con `pytest` y validar escenarios `CP-01` a `CP-07` y `CA-01` a `CA-05` sin conexión a internet.
  - Documentar instalación, descarga/ubicación del modelo en `data/`, uso, limitaciones y aviso no médico en `README.md`.
- **Entregable:** suite de pruebas aprobada, evidencia de ejecución offline y `README.md` completo.

## 11. Estrategia de pruebas

- **Unitarias:** estimación inicial de gramos sobre 400 g, recálculo individual por slider (0–500 g, paso 5 g), cálculo de macros desde JSON, porcentajes normalizados al 100% en gramos, cálculo de `plate_score` (0–100), reglas de balance general y alertas de los 3 perfiles en `test_calculator.py`, `test_evaluator.py` y `test_profiles.py`; operaciones CRUD y vaciado de historial en `test_history_repo.py` con SQLite temporal/en memoria.
- **Integración:** interacción entre `segmenter.py` (incluyendo escenario de cero detecciones y alimento sin entrada en JSON) y `calculator.py` / `evaluator.py` / `profiles.py` / `history_repo.py` en `test_vision_flow.py`.
- **Funcionales:** recorrido completo en Streamlit (`CP-01` a `CP-07`): subida de `.png` `<= 10 MB`, segmentación con áreas `> 0`, ajuste de slider de pollo de 100 g a 200 g, plato desequilibrado (70% arroz / 30% pollo / 0% vegetales), cambio de perfil (Déficit calórico a Ganancia muscular), guardar/eliminar en historial sin crear imágenes en disco y ejecución sin Wi-Fi.
- **Errores:** archivo no JPG/PNG, corrupto o `> 10 MB`; cámara sin permisos/no disponible; cero detecciones en imagen; alimento ausente en `fitfood_db.json`; error de lectura/escritura en `history.db`.

| Requisito | Prueba | Evidencia |
|---|---|---|
| RF-01 | `CP-01` y validación de archivo `> 10 MB` / formato inválido / cámara no disponible | Salida de `pytest` y captura/registro de validación en UI |
| RF-02 | `CP-02` y flujo con cero detecciones (`test_vision_flow.py`) | Resultado de `pytest` verificando máscaras, áreas `> 0` y manejo seguro sin detecciones |
| RF-03 | `CP-03` y pruebas unitarias de `calculator.py` | Salida de `pytest` comprobando recálculo individual por slider (0–500 g, paso 5 g) |
| RF-04 | `CP-04` y pruebas unitarias de `evaluator.py` | Salida de `pytest` validando porcentajes en gramos, dona Plotly y `plate_score` (0–100) |
| RF-05 | `CP-05` y pruebas unitarias de `profiles.py` | Salida de `pytest` verificando alertas de los 3 perfiles y recálculo `< 0.5 s` |
| RF-06 | `CP-06` y pruebas unitarias de `history_repo.py` | Salida de `pytest` con SQLite temporal/en memoria y verificación de ausencia de imágenes en `data/` |
| RNF-01 / RNF-02 | `CP-07` y medición de tiempo de análisis en CPU sin Wi-Fi | Registro de ejecución offline y latencia `< 4 s` en equipo de referencia |

## 12. Seguridad y errores

- **Riesgos:** captura accidental de rostros o fondos con datos personales en cámara web; subida de archivos maliciosos, corruptos o muy pesados; inyección SQL; fugas de datos o imágenes en disco; interpretaciones clínicas erróneas por parte del usuario.
- **Validaciones:** validar extensión (`.jpg`, `.jpeg`, `.png`), peso `<= 10 MB` e integridad de imagen antes de procesar; verificar que existan detecciones válidas antes de calcular proporciones o guardar en `history.db`; usar consultas SQL parametrizadas en `history_repo.py`; no guardar rostros, datos personales identificables ni imágenes en disco.
- **Respuesta ante fallos:** mostrar mensajes claros y amigables en español en Streamlit sin exponer trazas técnicas ni cerrar la aplicación; omitir del cálculo numérico los ítems no encontrados en `fitfood_db.json` notificando en la UI; preservar resultados actuales en pantalla ante fallos de `history.db`; mantener siempre visible el aviso de carácter informativo/educativo (no médico).

## 13. Riesgos técnicos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Latencia superior a 4 segundos al ejecutar `YOLOv8n-seg` solo en CPU | Alto | Usar variante ligera `YOLOv8n-seg`, cachear el modelo en memoria/sesión, redimensionar entradas de forma controlada y medir tiempos en el equipo de referencia (`ASUS Vivobook X16`) |
| Cobertura o precisión limitada del catálogo de 25–35 alimentos | Medio | Acotar explícitamente el catálogo a 25–35 alimentos comunes, permitir ajuste manual de gramos mediante sliders (0–500 g, paso 5 g) y documentar limitaciones en `README.md` |
| Re-ejecución accidental de YOLO al mover sliders o cambiar de perfil | Medio | Almacenar resultados de segmentación en `st.session_state` y recalcular únicamente `nutrition/` y `ui/` ante cambios de perfil o sliders |
| Archivos pesados (`.pt` o `.db`) subidos por descuido a Git | Medio | Configurar `.gitignore` para excluir entornos virtuales, `.db`/`.sqlite` y archivos `.pt` `> 50 MB`, documentando la configuración local |

## 14. Control de versiones

- **Repositorio:** `https://github.com/Andres01-my/FitFood.git`
- **Rama principal:** `main` (versión estable para demo).
- **Estrategia de integración:** rama `dev` para integración y ramas por funcionalidad con prefijos `feat/`, `fix/` o `docs/` (ej. `feat/healthy-plate-evaluator`), integrando hacia `main` una vez cumplidas las pruebas requeridas.
- **Reglas para commits y revisiones:** usar Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`); cualquiera de los tres responsables (`Andres Mesa Yepes`, `Juan Esteban Serna Grajales` o `David Muñoz`) puede revisar y aprobar cambios antes de hacer merge a `main`, recomendando revisión cruzada para cambios estructurales.

## 15. Criterios para iniciar la implementación

- [x] Constitución aprobada.
- [x] Especificación revisada.
- [x] Preguntas críticas de clarificación resueltas.
- [x] Arquitectura y dependencias aprobadas.
- [x] Responsabilidades de módulos definidas.
- [x] Estrategia de pruebas definida.

## 16. Decisiones técnicas

| Fecha | Decisión | Justificación | Responsable |
|---|---|---|---|
| 2026-11-26 | Separar persistencia en `fitfood_db.json` (catálogo) y `history.db` (historial SQLite) | Facilita editar/versionar el catálogo de 25–35 alimentos en JSON y mantener un historial local estructurado y offline en SQLite | Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales |
| 2026-11-26 | Estandarizar gráficos en Streamlit con Plotly | Unifica el gráfico de dona del Plato Saludable y el resumen visual sin duplicar librerías gráficas | Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales |
| 2026-11-26 | Calcular proporciones del Plato Saludable en gramos (normalizados al 100%) con puntaje 0–100 y sliders de 0–500 g (paso 5 g) | Refleja directamente las porciones estimadas y ajustadas por el usuario con recálculo instantáneo (`< 0.5 s`) sin re-ejecutar YOLO | Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales |
| 2026-11-26 | Mantener el balance general (50/25/25) separado de las alertas por perfil | Evita ambigüedades entre el equilibrio general del plato y los criterios específicos de cada perfil | Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales |
| 2026-12-02 | Cambiar `YOLOv8n-seg` (COCO) por `YOLOE-seg` de Ultralytics con las clases del catálogo, y rechazar imágenes que no sean un plato de comida | El modelo COCO solo conocía 10 de los 33 alimentos; YOLOE permite detectar todo el catálogo sin entrenar, sigue siendo local/offline y de la misma librería | David Muñoz |

## 17. Resultado esperado

Al finalizar la implementación, el repositorio contendrá la estructura modular definida (`src/vision/`, `src/nutrition/`, `src/storage/`, `src/ui/`, `data/` y `tests/`) ejecutable con `streamlit run src/app.py` en entorno offline, cumpliendo los requisitos funcionales `RF-01` a `RF-06`, requisitos no funcionales `RNF-01` a `RNF-05`, criterios de aceptación `CA-01` a `CA-05` y casos de prueba `CP-01` a `CP-07` verificados con `pytest`.