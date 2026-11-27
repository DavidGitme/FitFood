# TASKS.md — FITFOOD

> **Etapa SDD:** planificación de tareas e implementación  
> **Propósito:** dividir el plan en tareas pequeñas, ordenadas y verificables.

| Campo | Valor |
|---|---|
| Proyecto | FITFOOD |
| Versión | 1.0 |
| Responsable | Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales - David Muñoz |
| Fecha | 2026-11-26 |

## 1. Objetivo

Organizar la implementación de **FITFOOD** en tareas secuenciales, pequeñas y verificables alineadas con `CONSTITUTION.md`, `PROJECT_SPEC.md` y `PLAN.md`, trabajando de a una tarea a la vez y exigiendo evidencia antes de marcar cada tarea como completada.

## 2. Reglas de ejecución

1. Leer `CONSTITUTION.md`, `PROJECT_SPEC.md` y `PLAN.md`.
2. Seguir el orden y las dependencias entre tareas.
3. Implementar una tarea verificable a la vez.
4. No agregar funcionalidades no especificadas.
5. Ejecutar y registrar las pruebas disponibles.
6. Marcar una tarea completa solo con evidencia.

## 3. Estados

- **Pendiente:** aún no iniciada.
- **En progreso:** en desarrollo.
- **Bloqueada:** no puede continuar.
- **En revisión:** requiere validación.
- **Completada:** cumple el criterio y tiene evidencia.

## 4. Fase 1 — Preparación

### T01 — Estructura del repositorio, dependencias y `.gitignore`

- **Objetivo:** crear la estructura de carpetas del proyecto, definir las dependencias obligatorias en `requirements.txt` y configurar `.gitignore` para excluir entornos virtuales, bases de datos locales y pesos `.pt` mayores a 50 MB.
- **Requisitos relacionados:** RNF-04, RNF-05
- **Archivos afectados:** `requirements.txt`, `.gitignore`, `data/models/.gitkeep`, `src/vision/__init__.py`, `src/nutrition/__init__.py`, `src/storage/__init__.py`, `src/ui/__init__.py`
- **Dependencias:** Ninguna
- **Responsable:** Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales - David Muñoz
- **Estado:** Completada

**Actividades:**

- [x] Crear la estructura de carpetas definida en `PLAN.md`.
- [x] Configurar `requirements.txt` con Python 3.10+, Ultralytics, OpenCV, Pillow, Streamlit, Plotly, Pytest y NumPy.
- [x] Configurar `.gitignore` según las restricciones de archivos pesados y secretos.

**Criterio de finalización:** la estructura de carpetas existe y el entorno puede instalar las dependencias declaradas sin errores.

**Evidencia:** commit en rama de trabajo y salida de instalación/verificación del entorno.

### T02 — Catálogo nutricional base en JSON (`data/fitfood_db.json`)

- **Objetivo:** construir el catálogo local de 25 a 35 alimentos comunes con sus valores nutricionales por 100 g y su categoría del Plato Saludable.
- **Requisitos:** RF-02, RF-03, RF-04
- **Dependencias:** T01
- **Responsable:** Andres Esteban Mesa Yepes - Juan Esteban Serna Grajales - David Muñoz
- **Estado:** Completada

- [x] Crear `data/fitfood_db.json` con 25 a 35 alimentos comunes, calorías, proteínas, carbohidratos, grasas por 100 g y categoría.
- [x] Validar que el JSON sea sintácticamente válido y cubra las categorías del Evaluador del Plato Saludable.

**Criterio de finalización:** `data/fitfood_db.json` carga correctamente en Python y contiene entre 25 y 35 alimentos con campos completos.

**Evidencia:** prueba de carga/validación del JSON y commit correspondiente.

## 5. Fase 2 — Desarrollo del núcleo

### T03 — Cálculo de gramos, macros y Evaluador del Plato Saludable (`nutrition`)

- **Objetivo:** implementar la estimación de gramos (base 400 g y ajuste manual con sliders de 0–500 g en pasos de 5 g), cálculo de macros, proporciones en gramos normalizadas al 100%, puntaje `plate_score` (0–100) y alertas de los 3 perfiles.
- **Módulo:** `nutrition` (`src/nutrition/calculator.py`, `src/nutrition/evaluator.py`, `src/nutrition/profiles.py`)
- **Requisito:** RF-03, RF-04, RF-05, RN-01, RN-02, RN-03
- **Dependencias:** T01, T02
- **Estado:** Completada

- [x] Crear archivos `calculator.py`, `evaluator.py` y `profiles.py`.
- [x] Implementar estimación inicial sobre 400 g, recálculo individual por slider (0–500 g, paso 5 g) y cálculo de `FoodNutrition` y totales.
- [x] Implementar evaluación del Plato Saludable (porcentajes en gramos, `plate_score` 0–100, recomendación general) y alertas de los 3 perfiles (Balanceado / Mantenimiento, Déficit calórico, Ganancia muscular).
- [x] Ejecutar pruebas unitarias con `pytest` en `tests/test_calculator.py`, `tests/test_evaluator.py` y `tests/test_profiles.py`.

**Criterio de finalización:** todas las pruebas unitarias de `nutrition` pasan con `pytest` cubriendo `CP-03`, `CP-04` y `CP-05`.

**Evidencia:** salida de ejecución de `pytest` para `test_calculator.py`, `test_evaluator.py` y `test_profiles.py`.

### T04 — Repositorio SQLite de historial local (`storage`) y segmentación (`vision`)

- **Objetivo:** implementar el repositorio SQLite parametrizado para el historial (`data/history.db`) y el módulo de segmentación con `YOLOv8n-seg` en CPU, incluyendo manejo de cero detecciones.
- **Requisito:** RF-02, RF-06, RNF-01, RNF-02, RNF-04
- **Dependencias:** T01, T02
- **Estado:** Completada

- [x] Implementar `src/storage/history_repo.py` (`init_db`, `save_meal`, `get_all_meals`, `delete_meal`, `clear_history`) con consultas parametrizadas y sin guardar imágenes.
- [x] Implementar `src/vision/segmenter.py` (`load_model`, `segment_plate`) en memoria con cálculo de área en píxeles, anotación visual y manejo de cero detecciones.
- [x] Ejecutar pruebas de `history_repo.py` (BD temporal/en memoria) y flujo/cero detecciones en `tests/test_history_repo.py` y `tests/test_vision_flow.py`.

**Criterio de finalización:** las pruebas de `storage` y `vision` pasan con `pytest` verificando cero detecciones y persistencia estructurada sin imágenes.

**Evidencia:** salida de ejecución de `pytest` para `test_history_repo.py` y `test_vision_flow.py`.

## 6. Fase 3 — Interfaz e integración

### T05 — Vistas de Streamlit y gestión de estado (`ui`)

- **Objetivo:** implementar la interfaz en Streamlit (`app.py`, `analyzer_view.py`, `history_view.py`) con cámara/subida (`<= 10 MB`), sliders (0–500 g, paso 5 g), gráfico de dona en Plotly, alertas por perfil, aviso no médico y gestión de historial.
- **Requisito:** RF-01, RF-03, RF-04, RF-05, RF-06, RNF-02, RNF-03, RNF-05
- **Dependencias:** T03, T04
- **Estado:** En revisión

- [ ] Crear controles de barra lateral (3 perfiles y aviso no médico) y pestañas de entrada (cámara con aviso de enfocar solo el plato y subida `.jpg`/`.jpeg`/`.png` `<= 10 MB`).
- [ ] Conectar `vision`, `nutrition` y `storage` usando `st.session_state` sin re-ejecutar YOLO al cambiar perfil o mover sliders.
- [ ] Mostrar errores y avisos comprensibles (archivo inválido/`> 10 MB`, sin cámara, cero detecciones sin guardar en historial, alimento faltante en JSON, error de BD).
- [ ] Probar el recorrido completo del usuario en `analyzer_view.py` y `history_view.py`.

**Criterio de finalización:** la aplicación inicia con `streamlit run src/app.py` y permite completar el flujo de análisis, ajuste por *slider*, cambio de perfil y gestión de historial.

**Evidencia:** capturas/registro de ejecución de la UI y pruebas manuales de `CP-01` a `CP-06`.

### T06 — Integración de módulos y recálculo reactivo

- **Objetivo:** verificar la integración completa entre `ui`, `vision`, `nutrition` y `storage` bajo los criterios de rendimiento y restricciones negativas.
- **Dependencias:** T03, T04, T05
- **Estado:** En revisión

- [ ] Integrar componentes y verificar tipos de datos entre capas (`DetectedFood`, `FoodNutrition`, `PlateEvaluation`, `ProfileAlert`, `MealRecord`).
- [ ] Verificar entradas y salidas ante cambios de perfil, ajustes de sliders (`< 0.5 s` sin re-ejecutar YOLO) y guardado/eliminación en historial.
- [ ] Registrar defectos de integración en la tabla de errores si se presentan.

**Criterio de finalización:** el flujo integrado funciona sin excepciones no controladas ni re-ejecución innecesaria de `YOLOv8n-seg` y cumple `CA-02` y `CA-03`.

**Evidencia:** registro de pruebas de integración y lista de defectos (si aplica).

## 7. Fase 4 — Pruebas

### T07 — Ejecutar pruebas integrales y offline

- **Objetivo:** validar los criterios de aceptación (`CA-01` a `CA-05`) y casos de prueba (`CP-01` a `CP-07`) en modo offline.
- **Estado:** En revisión

- [ ] Ejecutar casos normales (`CP-01` a `CP-06`).
- [ ] Ejecutar casos de error y modo sin Wi-Fi (`CP-07`, archivo `> 10 MB`/inválido, sin cámara, cero detecciones).
- [ ] Registrar resultados observados.
- [ ] Comparar con los criterios de aceptación (`CA-01` a `CA-05`).
- [ ] Corregir defectos prioritarios.
- [ ] Repetir las pruebas afectadas.

**Criterio de finalización:** 100% de pruebas unitarias/de flujo en `pytest` aprobadas y criterios `CA-01` a `CA-05` verificados sin conexión a internet.

**Evidencia:** matriz de pruebas completa y salida de `pytest`.

## 8. Fase 5 — Documentación y entrega

### T08 — Documentación (`README.md`)

- [x] Completar `README.md`.
- [x] Documentar instalación y ejecución (`streamlit run src/app.py`) y ubicación/descarga del modelo en `data/`.
- [x] Explicar funcionalidades, perfiles, Evaluador del Plato Saludable, historial y aviso informativo no médico.
- [x] Registrar limitaciones y errores conocidos.

**Estado:** Completada

### T09 — Entrega final

- [ ] Revisar todos los criterios de aceptación.
- [ ] Comprobar restricciones (`CONSTITUTION.md` y `PROJECT_SPEC.md`).
- [ ] Organizar el repositorio (`dev` / `main`, sin archivos pesados prohibidos).
- [ ] Preparar demostración.
- [ ] Entregar evidencias.

**Estado:** Pendiente

## 9. Registro de errores

| ID | Error | Tarea relacionada | Estado |
|---|---|---|---|
| BUG-01 | El modelo preentrenado (COCO) solo reconoce 10 de los 33 alimentos del catálogo; se requiere entrenar un modelo propio | T04 | Pendiente |

## 10. Resumen de avance

| Tarea | Responsable | Estado | Evidencia |
|---|---|---|---|
| T01 | Equipo | Completada | Estructura creada; `pip install -r requirements.txt` sin errores |
| T02 | Equipo | Completada | `test_catalog_has_25_to_35_foods_with_all_fields` aprobada (33 alimentos) |
| T03 | Equipo | Completada | `pytest`: 15 pruebas de `test_calculator.py`, `test_evaluator.py` y `test_profiles.py` aprobadas (CP-03, CP-04, CP-05) |
| T04 | Equipo | Completada | `pytest`: 12 pruebas de `test_history_repo.py` y `test_vision_flow.py` aprobadas (cero detecciones, validación de imagen, SQLite temporal) |
| T05 | Equipo | En revisión | App inicia sin excepciones (Streamlit AppTest) y cambia de perfil sin error. Faltan pruebas manuales con cámara y fotos reales (CP-01 a CP-06) |
| T06 | Equipo | En revisión | Detecciones en `st.session_state`; YOLO solo corre con imagen nueva. Falta medir en el ASUS Vivobook X16 |
| T07 | Equipo | En revisión | `pytest`: 27/27 aprobadas. Falta CP-07 sin Wi-Fi en el equipo de referencia |
| T08 | Equipo | Completada | `README.md` y `data/README.md` creados |
| T09 | Equipo | Pendiente | — |

## 11. Checklist final

- [ ] Tareas obligatorias terminadas y comprobadas.
- [ ] Requisitos implementados.
- [ ] Restricciones respetadas.
- [ ] Pruebas documentadas.
- [ ] Errores críticos resueltos.
- [ ] Código y documentación entregados.

## 12. Cierre

- **Estado del proyecto:** En progreso
- **Tareas completadas:** 5 de 9
- **Pruebas ejecutadas:** 27 automáticas (27 aprobadas)
- **Errores pendientes:** 1 (BUG-01)
- **Observaciones:** documentos `CONSTITUTION.md`, `PROJECT_SPEC.md`, `PLAN.md` y `TASKS.md` listos para iniciar la Fase 1 (`T01`).