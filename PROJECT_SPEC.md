# PROJECT_SPEC.md — FITFOOD

> **Etapa SDD:** 2. Especificación  
> **Propósito:** definir qué construir, para quién, con qué requisitos y cómo comprobarlo.

| Campo | Valor |
|---|---|
| Proyecto | FITFOOD |
| Versión | 1.0 |
| Responsable | Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales - David Muñoz |
| Fecha | 2026-11-26 |
| Estado | Aprobado |

## 1. Descripción general

**FITFOOD** es una aplicación web local desarrollada en Python y Streamlit que utiliza visión por computadora (`YOLOv8n-seg`) para detectar alimentos en un plato mediante la cámara o una imagen cargada. Gracias a esto se estiman porciones en gramos, se calculan las calorías y los macronutrientes (proteínas, carbohidratos y grasas), se evalúa el equilibrio del plato saludable, se generan alertas según el perfil nutricional seleccionado (Balanceado / Mantenimiento, Déficit calórico o Ganancia muscular) y se guarda un historial local de comidas en SQLite.

## 2. Objetivos

### Objetivo general

Desarrollar una aplicación local y funcional que analice platos de comida mediante visión por computadora para estimar su valor nutricional, medir su balance y generar recomendaciones según el objetivo del usuario.

### Objetivos específicos

1. Implementar un pipeline de segmentación de instancias con `YOLOv8n-seg` capaz de identificar un catálogo acotado de 25 a 35 alimentos comunes desde cámara web o archivo de imagen.
2. Calcular de forma automática el peso estimado en gramos proporcional al área segmentada, permitiendo ajuste manual mediante controles deslizantes, y cruzarlo con una base nutricional local en JSON.10
3. Incorporar un Evaluador del Plato Saludable (gráfico de dona con Plotly) y un motor de alertas dinámicas para tres perfiles: Balanceado / Mantenimiento, Déficit calórico y Ganancia muscular.
4. Persistir el historial local de análisis nutricionales en SQLite sin almacenar imágenes en disco.

## 3. Usuarios y necesidades

- **Usuarios:** personas interesadas en conocer el contenido nutricional de sus comidas diarias, estudiantes, personas que quieren bajar de peso o comer más saludable.
- **Problema:** estimar calorías, macronutrientes y el balance real de un plato, ya que de forma manual es problemático o difícil.
- **Beneficio esperado:** obtener de forma inmediata el aporte nutricional de cada plato y generar recomendaciones según el objetivo del usuario, sin depender de internet.

## 4. Alcance

### Incluye

- Captura de imagen desde la cámara web y carga de imágenes desde archivo (`.jpg`, `.jpeg`, `.png`, máximo 10 MB).
- Detección y segmentación de un catálogo acotado de 25 a 35 alimentos comunes.
- Estimación automática de gramos basada en el área relativa del alimento en el plato con controles deslizantes (0 g a 500 g en pasos de 5 g) para permitir un ajuste manual individual.
- Cálculo de calorías, proteínas, carbohidratos y grasas totales y por ingrediente.
- Evaluador del Plato Saludable (proporción en gramos de vegetales/frutas, proteínas y carbohidratos) con gráfico de dona en Plotly, puntaje de 0 a 100 y recomendaciones.
- Selector de 3 perfiles (Balanceado / Mantenimiento, Déficit calórico, Ganancia muscular) con recálculo inmediato de alertas sobre el plato analizado.
- Historial local de comidas en SQLite (solo datos estructurados, sin guardar imágenes ni registros vacíos).

### No incluye

- Detección de platos complejos con ingredientes ocultos o licuados (sopas mezcladas, salsas internas, aceites no visibles).
- Reconocimiento de más de 35 alimentos fuera del catálogo entrenado/configurado.
- Autenticación de usuarios, perfiles médicos clínicos o diagnósticos de salud.
- Sincronización en la nube, APIs externas en tiempo de ejecución o almacenamiento de fotografías en disco.

## 5. Requisitos funcionales

### RF-01 — Carga y captura de imagen

- **Descripción:** el sistema debe permitir obtener la imagen de un plato mediante dos modos: cámara web en vivo (con captura de fotograma y aviso de enfocar solo el plato) o subida de un archivo local (`.jpg`, `.jpeg`, `.png` de hasta 10 MB).
- **Entrada:** flujo de cámara web o archivo de imagen seleccionado por el usuario.
- **Salida:** vista previa de la imagen capturada/cargada lista para análisis.

### RF-02 — Segmentación de alimentos

- **Descripción:** el sistema debe procesar la imagen con `YOLOv8n-seg`, identificar los alimentos pertenecientes al catálogo soportado y dibujar sus máscaras de segmentación y etiquetas sobre la imagen.
- **Entrada:** imagen válida en memoria.
- **Salida:** imagen anotada con máscaras/etiquetas y lista de detecciones con clase, confianza y área en píxeles.

### RF-03 — Estimación nutricional y ajuste manual

- **Descripción:** el sistema debe estimar los gramos de cada alimento detectado según su proporción de área en el plato, calcular calorías, proteínas, carbohidratos y grasas, y ofrecer sliders (0 g a 500 g, paso de 5 g) para que el usuario ajuste manualmente cada alimento de forma independiente.
- **Entrada:** lista de detecciones con áreas y ajustes manuales opcionales del usuario.
- **Salida:** tabla desglosada por alimento y totales nutricionales actualizados en tiempo real.

### RF-04 — Evaluador del Plato Saludable

- **Descripción:** el sistema debe agrupar los alimentos detectados en tres categorías principales (vegetales/frutas, proteínas, carbohidratos), calcular su porcentaje normalizado al 100% con base en los gramos del plato, calcular un puntaje de balance (0 a 100) y mostrar un gráfico de dona junto con una recomendación de balance.
- **Entrada:** alimentos calculados en gramos y su categoría nutricional.
- **Salida:** gráfico de dona en Plotly, puntaje de 0 a 100 y mensaje de evaluación del balance general del plato.

### RF-05 — Alertas por perfil nutricional

- **Descripción:** el sistema debe permitir seleccionar entre 3 perfiles (Balanceado / Mantenimiento, Déficit calórico, Ganancia muscular) y evaluar reglas específicas sobre el plato analizado, recalculando las alertas al instante al cambiar de perfil sin perder el balance general del plato.
- **Entrada:** perfil seleccionado + totales nutricionales y proporciones del plato.
- **Salida:** lista de alertas (verde/amarillo/rojo) y sugerencias adaptadas al perfil activo.

### RF-06 — Historial local de comidas

- **Descripción:** el sistema debe permitir guardar el resultado del análisis actual (siempre que existan detecciones válidas) en una base de datos SQLite local, consultar registros previos, eliminar registros individuales (o vaciar historial) y mostrar un mensaje informativo cuando esté vacío.
- **Entrada:** acción "Guardar en historial" o acción de eliminación del usuario.
- **Salida:** confirmación de guardado/eliminación y tabla de registros históricos (fecha/hora, perfil, alimentos, gramos, calorías, macros y puntaje).

## 6. Requisitos no funcionales

- **RNF-01 (Rendimiento):** el análisis completo de una imagen (segmentación + cálculos + renderizado) debe ejecutarse en menos de 4 segundos en un portátil con solo CPU (referencia: ASUS Vivobook X16).
- **RNF-02 (Seguridad):** ejecución 100% offline; las imágenes se procesan únicamente en memoria RAM y nunca se guardan en disco ni se envían a servicios externos.
- **RNF-03 (Usabilidad):** interfaz clara e intuitiva en español, con aviso visible de carácter informativo/educativo (no médico) y cambio de perfil en un solo clic.
- **RNF-04 (Mantenibilidad):** código modular separado por responsabilidades (`vision`, `nutrition`, `storage`, `ui`) con cobertura de pruebas unitarias para lógica nutricional, almacenamiento y manejo de cero detecciones.
- **RNF-05 (Compatibilidad):** ejecutable en Windows/Linux con Python 3.10+ y navegadores modernos (Chrome, Edge, Firefox) a través de Streamlit.

## 7. Tecnologías

| Tecnología | Función | Obligatoria |
|---|---|---|
| Python 3.10+ | Lenguaje de desarrollo | Sí |
| Ultralytics (`YOLOv8n-seg`) | Detección y segmentación de alimentos en CPU | Sí |
| OpenCV / Pillow | Manipulación de imágenes y máscaras | Sí |
| Streamlit | Interfaz web interactiva (cámara, archivos, controles) | Sí |
| SQLite3 | Persistencia local del historial de comidas | Sí |
| JSON | Catálogo local de valores nutricionales (por 100 g) y categoría | Sí |
| Plotly | Gráfico de dona para el Evaluador del Plato Saludable y resumen | Sí |
| Pytest | Pruebas unitarias y de integración | Sí |

## 8. Arquitectura propuesta

- **Estilo arquitectónico:** arquitectura modular en capas (Presentación, Servicios/Dominio, Inferencia ML y Persistencia).
- **Motivo:** mantiene la interfaz de Streamlit libre de lógica de negocio e inferencia, facilitando pruebas unitarias y reemplazo futuro del modelo o la base nutricional.
- **Componentes principales:**
  1. `ui`: vistas y controles de Streamlit.
  2. `vision`: carga del modelo `YOLOv8n-seg`, inferencia y cálculo de áreas.
  3. `nutrition`: catálogo nutricional, cálculo de gramos/macros, Evaluador del Plato Saludable y motor de alertas por perfil.
  4. `storage`: repositorio SQLite para el historial local.

> La arquitectura técnica detallada se desarrolla en `PLAN.md`.

## 9. Estructura inicial de carpetas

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
│   ├── models/                 # Pesos .pt de YOLOv8n-seg (ignorado si excede 50 MB)
│   ├── fitfood_db.json         # Tabla nutricional local (25-35 alimentos)
│   └── history.db              # Base SQLite generada localmente (en .gitignore)
├── src/
│   ├── app.py                  # Punto de entrada de Streamlit
│   ├── vision/
│   │   └── segmenter.py        # Inferencia YOLOv8n-seg y cálculo de áreas
│   ├── nutrition/
│   │   ├── calculator.py       # Estimación de gramos y macros
│   │   ├── evaluator.py        # Evaluador del Plato Saludable
│   │   └── profiles.py         # Motor de alertas para los 3 perfiles
│   ├── storage/
│   │   └── history_repo.py     # CRUD en SQLite
│   └── ui/
│       ├── analyzer_view.py    # Vista principal (cámara/subida + resultados)
│       └── history_view.py     # Vista de historial local
└── tests/
    ├── test_calculator.py
    ├── test_evaluator.py
    ├── test_profiles.py
    ├── test_history_repo.py
    └── test_vision_flow.py
```

## 10. Módulos

### Módulo 1 — vision (`segmenter.py`)

- **Responsabilidad:** cargar el modelo `YOLOv8n-seg`, ejecutar la inferencia sobre una imagen en memoria, filtrar por umbral de confianza y devolver máscaras, imagen anotada y área en píxeles de cada alimento.
- **Funciones:** `load_model()`, `segment_plate(image, conf_threshold)`.
- **Requisitos relacionados:** RF-02.

### Módulo 2 — nutrition (`calculator.py`, `evaluator.py`, `profiles.py`)

- **Responsabilidad:** estimar gramos por proporción de área, calcular macros desde `fitfood_db.json`, evaluar proporciones del Plato Saludable (0 a 100) y generar alertas según el perfil activo.
- **Funciones:** `estimate_grams()`, `calculate_nutrition()`, `evaluate_healthy_plate()`, `evaluate_profile_alerts()`.
- **Requisitos relacionados:** RF-03, RF-04, RF-05.

### Módulo 3 — storage (`history_repo.py`)

- **Responsabilidad:** gestionar la creación de la tabla local en SQLite (`data/history.db`) y las operaciones de guardado, lectura y eliminación del historial de comidas mediante consultas parametrizadas.
- **Funciones:** `init_db()`, `save_meal()`, `get_all_meals()`, `delete_meal()`, `clear_history()`.
- **Requisitos relacionados:** RF-06.

### Módulo 4 — ui (`app.py`, `analyzer_view.py`, `history_view.py`)

- **Responsabilidad:** renderizar la interfaz en Streamlit, capturar imágenes (cámara/archivo), mostrar sliders de ajuste, gráfico de dona en Plotly, alertas e historial.
- **Funciones:** `render_analyzer()`, `render_history()`.
- **Requisitos relacionados:** RF-01, RF-03, RF-04, RF-05, RF-06.

## 11. Entidades y datos principales

| Entidad o dato | Atributo | Tipo | Propósito |
|---|---|---|---|
| DetectedFood | name, confidence, area_px, category | str, float, int, str | Representa un alimento segmentado por el modelo. |
| FoodNutrition | name, category, grams, calories, protein_g, carbs_g, fat_g | str, str, float | Aporte nutricional calculado para un alimento del plato. |
| PlateEvaluation | veggies_pct, protein_pct, carbs_pct, score, feedback | float, int, str | Resultado del Evaluador del Plato Saludable (`score` de 0 a 100). |
| ProfileAlert | profile, level (`ok`/`warning`/`danger`), message | str | Alerta generada según el perfil seleccionado. |
| MealRecord | id, timestamp, profile, foods_json, total_calories, total_protein, total_carbs, total_fat, plate_score | int, str, float | Registro persistido en SQLite para el historial local. |

## 12. Gestión de estado

- **Estados que cambian:** imagen actual en memoria, detecciones del último análisis, valores ajustados de los sliders de gramos, perfil nutricional activo y pestaña seleccionada (Analizar / Historial).
- **Cómo se administrarán:** mediante `st.session_state` de Streamlit, evitando re-ejecutar la inferencia de YOLO cada vez que el usuario cambia de perfil o mueve un slider de gramos.
- **Si no aplica:** Sí aplica.

## 13. Interfaz de usuario

- **Tipo:** Web local (Streamlit).
- **Pantalla o vista 1:** Selector de perfil en barra lateral (Balanceado / Mantenimiento, Déficit calórico, Ganancia muscular) + aviso informativo no médico. Pestañas de entrada: Usar cámara (`st.camera_input`, con recordatorio de enfocar solo el plato) y Subir imagen (`st.file_uploader`, máx. 10 MB). Panel de resultados: imagen segmentada, tabla de alimentos con sliders de gramos (0–500 g), métricas totales (kcal, proteína, carbohidratos, grasa), sección de balance general con gráfico de dona en Plotly, sección aparte de tarjetas de alertas del perfil y botón "Guardar en historial".
- **Pantalla o vista 2:** Tabla con comidas guardadas, resumen de calorías/proteínas registradas y opción para eliminar registros individuales o vaciar historial.
- **Accesibilidad básica:** etiquetas claras en español, contraste legible en alertas (uso de íconos + texto, no solo color) y diseño adaptable a pantalla de portátil.

## 14. Navegación y flujo

1. El usuario selecciona su perfil nutricional (Balanceado / Mantenimiento, Déficit calórico o Ganancia muscular).
2. Elige entre encender la cámara y capturar foto, o subir una imagen desde el equipo.
3. El sistema valida formato/tamaño (máx. 10 MB) y ejecuta `YOLOv8n-seg`.
4. Se muestran las máscaras sobre el plato, el desglose nutricional (con sliders editables), el balance general con gráfico de dona del Plato Saludable y las alertas específicas del perfil.
5. Si el usuario cambia de perfil o ajusta un slider, los cálculos, proporciones y alertas se actualizan al instante sin volver a correr el modelo.
6. Opcionalmente, si hay detecciones válidas, el usuario hace clic en "Guardar en historial" para almacenar el registro en SQLite.

## 15. Persistencia de datos

- **Datos que deben guardarse:** únicamente metadatos y resultados numéricos del análisis (`MealRecord`).
- **Ubicación:** base de datos local `data/history.db` (SQLite).
- **Duración:** indefinida de forma local hasta que el usuario elimine registros individuales, vacíe el historial o borre el archivo `.db`.
- **Protección:** no se almacenan imágenes, registros vacíos ni datos personales identificables; consultas parametrizadas en SQLite para evitar inyección SQL.

## 16. Reglas de negocio

- **RN-01:** el peso estimado inicial de cada alimento se calcula proporcionalmente a su área segmentada sobre el área total de alimentos detectados, tomando como referencia un plato estándar de 400 g. Al ajustar manualmente el slider de un alimento (0 g a 500 g en pasos de 5 g), solo se recalculan el peso y los macros de ese alimento sin alterar los demás.
- **RN-02:** la referencia ideal del balance general del plato (calculada sobre los gramos totales) es 50% vegetales/frutas, 25% pro5teínas y 25% carbohidratos; desviaciones mayores a 15 en algún grupo generan una recomendación específica y reducen proporcionalmente el `plate_score` (0 a 100).
- **RN-03:** las alertas específicas por perfil se muestran de forma independiente al balance general:
  - Balanceado / Mantenimiento: alerta si algún grupo supera el 60% del plato o si faltan vegetales < 15%.
  - Déficit calórico: alerta si el plato supera 600 kcal o si los carbohidratos superan el 45% del plato.
  - Ganancia muscular: alerta si la proteína total del plato es menor a 30g o si las calorías totales son menores a 450kcal.
- **RN-04:** la interfaz debe mostrar siempre que los valores son estimaciones educativas y no sustituyen orientación médica o nutricional.

## 17. Restricciones negativas

El sistema **NO** debe:

- Guardar fotografías del usuario en disco ni enviarlas por red.
- Requerir conexión a internet para analizar platos o consultar el historial.
- Volver a ejecutar el modelo de ML al cambiar únicamente de perfil o al mover los sliders de gramos.
- Guardar registros vacíos en el historial cuando no se detecten alimentos.
- Fallar con una excepción no controlada cuando no se detecten alimentos en la imagen.

## 18. Manejo de errores

| Situación | Comportamiento esperado |
|---|---|
| Archivo subido no es JPG/PNG, supera 10 MB o está corrupto | Mostrar mensaje de error claro solicitando una imagen válida dentro del límite permitido. |
| Cámara web no disponible o sin permisos | Mostrar advertencia indicando cómo habilitar permisos y sugerir usar la pestaña "Subir imagen". |
| El modelo no detecta ningún alimento en la imagen | Mostrar aviso amigable ("No se detectaron alimentos del catálogo. Intenta mejorar la luz o acercar la cámara") sin guardar en historial ni romper la app. |
| Alimento detectado no existe en `fitfood_db.json` | Registrar advertencia en consola, omitir del cálculo numérico y notificar en la UI que ese ítem no tiene datos nutricionales. |
| Error al escribir/leer `history.db` | Mostrar notificación de error sin perder los resultados actuales en pantalla. |

## 19. Criterios de aceptación

- **CA-01:** al subir una imagen JPG/PNG válida 10MB o capturar desde la cámara, el sistema completa la segmentación y muestra resultados en menos de 4 segundos en CPU (ASUS Vivobook X16).
- **CA-02:** si el modelo detecta N alimentos del catálogo, la interfaz muestra N filas en la tabla nutricional con sus respectivos sliders de gramos (0–500 g).
- **CA-03:** al modificar un slider de gramos o cambiar entre los 3 perfiles, las calorías, macros, proporciones del plato y alertas se actualizan en menos de 0.5 segundos sin re-ejecutar YOLO.
- **CA-04:** al guardar una comida en el historial, el registro persiste tras recargar la página, puede eliminarse individualmente y no se crea ningún archivo de imagen en disco.
- **CA-05:** si se sube una imagen sin comida (ej. una mesa vacía), el sistema responde con un mensaje controlado sin cerrar la aplicación ni habilitar guardado vacío.

## 20. Casos de prueba

| ID | Requisito | Escenario | Resultado esperado |
|---|---|---|---|
| CP-01 | RF-01 | Subir imagen `.png` 10MB de un plato con arroz, pollo y ensalada | Imagen cargada y vista previa visible. |
| CP-02 | RF-02 | Ejecutar segmentación sobre imagen de prueba | Devuelve máscaras, etiquetas y áreas > 0 para los alimentos detectados. |
| CP-03 | RF-03 | Ajustar slider de pollo de 100 g a 200 g | Calorías y proteína del pollo se duplican y el total se recalcula sin alterar los demás alimentos. |
| CP-04 | RF-04 | Analizar plato con 70% arroz y 30% pollo (0% vegetales) | Gráfico de dona refleja 0% vegetales, `plate_score` penaliza el desbalance y muestra recomendación de agregar verduras. |
| CP-05 | RF-05 | Cambiar perfil de Déficit calórico a Ganancia muscular en un plato de 700 kcal y 20 g de proteína | En Déficit alerta por exceso de calorías; en Ganancia alerta por baja proteína. |
| CP-06 | RF-06 | Guardar análisis, abrir pestaña Historial y eliminar un registro | Registro aparece con fecha, perfil y totales; al eliminarlo desaparece; no existen imágenes guardadas en `data/`. |
| CP-07 | RNF-02 | Desconectar Wi-Fi y ejecutar flujo completo (incluyendo imagen sin comida) | La aplicación funciona sin errores de red y maneja cero detecciones sin fallar. |

## 21. Instrucciones para la IA

1. Leer `CONSTITUTION.md` y este documento (`PROJECT_SPEC.md`).
2. Respetar el alcance y las tecnologías autorizadas.
3. No inventar funcionalidades ni dependencias.
4. Preguntar ante contradicciones.
5. Desarrollar tareas de `TASKS.md` una por una.
6. Explicar cambios y relacionarlos con requisitos.
7. Reportar pruebas ejecutadas y pendientes por separado.

## 22. Orden recomendado de implementación

1. Preparación del entorno, estructura de carpetas, `requirements.txt` y `data/fitfood_db.json`.
2. Módulo `nutrition` (cálculo de macros, Evaluador del Plato Saludable y motor de 3 perfiles) + pruebas unitarias.
3. Módulo `storage` (repositorio SQLite para historial local) + pruebas unitarias.
4. Módulo `vision` (integración de `YOLOv8n-seg` y cálculo de áreas en CPU) + prueba de flujo con cero detecciones.
5. Módulo `ui` (vistas en Streamlit con cámara, subida de archivo, sliders y gráfico de dona en Plotly).
6. Pruebas integrales offline y documentación final (`README.md`).

## 23. Resultado esperado

Una aplicación web local ejecutable con `streamlit run src/app.py` que permite enfocar un plato con la cámara o subir una foto, visualizar en segundos la segmentación de cada alimento, ajustar porciones individualmente, evaluar el balance del Plato Saludable, alternar en vivo entre Balanceado / Mantenimiento, Déficit calórico y Ganancia muscular para ver alertas inmediatas, y guardar o gestionar registros en un historial local en SQLite.

## 24. Definición de terminado

- [ ] Requisitos obligatorios implementados.
- [ ] Restricciones respetadas.
- [ ] Criterios de aceptación verificados.
- [ ] Casos de prueba documentados y ejecutados con `pytest`.
- [ ] Errores y limitaciones conocidos registrados.
- [ ] Código y documentación disponibles.

## 25. Registro de cambios

| Versión | Fecha | Modificación | Responsable |
|---|---|---|---|
| 1.0 | 2026-11-25 | Especificación inicial | Andres Esteban Mesa |
| 1.0 | 2026-11-26 | Resolución de ambigüedades, alineación con `CONSTITUTION.md`, corrección del Módulo 3 (`storage`), eliminación de texto residual y numeración única de casos de prueba | Andres Mesa Yepes - Juan Esteban Serna Grajales |