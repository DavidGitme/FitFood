# CONSTITUTION.md — FITFOOD

> **Etapa SDD:** 1. Constitución  
> **Propósito:** definir reglas y restricciones para el equipo y los agentes de IA.

| Campo | Valor |
|---|---|
| Proyecto | FITFOOD |
| Versión | 1.0 |
| Responsable | Andres Mesa Yepes - Juan Esteban Serna Grajales - David Muñoz |
| Fecha | 2026-11-26 |
| Estado | Aprobado |

## 1. Propósito

Este documento establece los principios, tecnologías, convenciones y restricciones que deben respetarse durante el desarrollo del proyecto FITFOOD.
Las reglas aquí definidas aplican tanto al equipo de desarrollo como a las herramientas de inteligencia artificial utilizadas.

## 2. Tecnologías obligatorias

| Tecnología | Uso | Justificación |
|---|---|---|
| Python 3.10+ | Lenguaje principal de desarrollo | Ecosistema estándar para Machine Learning, visión por computadora y prototipado rápido. |
| Ultralytics (YOLOv8-seg) | Detección y segmentación de instancias de alimentos | Permite identificar cada alimento por separado y calcular el área visual que ocupa en el plato de forma 100% local. |
| OpenCV (`cv2`) / Pillow | Procesamiento de imágenes y captura de fotogramas | Estándar para manipular imágenes provenientes de cámara web o archivos subidos y dibujar máscaras/anotaciones. |
| Streamlit | Interfaz gráfica web | Permite construir rápidamente una UI interactiva con entrada de cámara, carga de imágenes, selector de perfiles y gráficos sin separar frontend/backend. |
| JSON estructurado + SQLite | Tabla nutricional base (JSON) e historial de comidas local (SQLite) | JSON facilita versionar y editar la base nutricional; SQLite permite persistir el historial de comidas 100% offline y sin dependencias externas. |
| Plotly | Visualización de datos | Estandariza gráficos interactivos de dona para el Evaluador del Plato Saludable y resumen de macronutrientes con coherencia visual en Streamlit. |
| Pytest | Pruebas unitarias y de integración | Validación automática de cálculos nutricionales, reglas de perfiles y manejo de historial. |

## 3. Principios de desarrollo

- **Organización modular:** separar el código en módulos claros (`vision/`, `nutrition/`, `storage/`, `ui/`).
- **Separación de responsabilidades:** la interfaz en Streamlit (`ui/`) **no** debe contener lógica de inferencia del modelo, cálculo de calorías ni consultas directas a la base de datos; solo debe llamar a los servicios correspondientes.
- **Manejo robusto de errores:** validar siempre que la cámara esté disponible (mostrando un aviso amigable y manteniendo activa la carga desde archivo), que el archivo subido sea una imagen válida y que el modelo maneje correctamente casos donde no se detecte ningún alimento (mostrando mensaje informativo sin guardar registros vacíos en el historial).
- **Ejecución offline garantizada:** toda la aplicación debe funcionar sin conexión a internet una vez instalados los paquetes y descargados los pesos del modelo.
- **Pruebas y documentación:** antes de integrarse a `main`, deben existir pruebas automatizadas con `pytest` para funciones puras de `nutrition/` (cálculo de macros, proporciones del plato y alertas), pruebas de `storage/` con SQLite temporal o en memoria, y al menos una prueba de flujo que verifique el manejo de cero detecciones.

## 4. Convenciones de programación

- **Archivos:** `snake_case` (ej. `plate_analyzer.py`, `nutrition_db.py`).
- **Variables y funciones:** `snake_case` (ej. `calculate_macros()`, `user_profile`).
- **Clases y módulos:** `PascalCase` para clases (ej. `FoodSegmenter`, `ProfileAlertEngine`) y `snake_case` para módulos.
- **Comentarios:** usar *docstrings* en formato Google o NumPy para funciones públicas y clases; evitar comentarios obvios y documentar el *porqué* de fórmulas o umbrales (ej. estimación de gramos por área).
- **Estructura de carpetas recomendada:**
  - `src/vision/`: carga de YOLOv8-seg, inferencia y cálculo de áreas.
  - `src/nutrition/`: lectura de tabla nutricional JSON, cálculo de macros, evaluador del plato saludable (proporciones visuales por categoría) y motor de alertas por perfil (Mantenimiento / General, Déficit calórico, Ganancia muscular).
  - `src/storage/`: guardado y lectura del historial local de comidas en SQLite.
  - `src/ui/`: componentes de Streamlit.
  - `data/`: pesos del modelo (`.pt`, ignorados en Git si superan 50 MB), tabla nutricional base (`.json`), base de datos SQLite del historial (ignorada en Git) e instrucciones de descarga/ubicación (`data/README.md`).
  - `tests/`: pruebas unitarias y de flujo con `pytest`.

## 5. Restricciones no negociables

El proyecto **NO** debe:

- Enviar imágenes, capturas de cámara ni datos del usuario a APIs o servicios externos en la nube.
- Depender de conexión a internet durante su ejecución en vivo.
- Emitir diagnósticos médicos ni presentarse como reemplazo de un nutricionista o médico (debe incluir un aviso de carácter informativo/educativo).
- Mezclar la lógica de Machine Learning o reglas de negocio dentro de los archivos de interfaz de Streamlit.
- Subir al repositorio archivos pesados innecesarios (pesos `.pt` mayores a 50 MB, datasets completos, entornos virtuales `venv/` o `.venv/`, ni bases de datos locales `.db`/`.sqlite` con datos de prueba).

## 6. Seguridad y privacidad

- **Datos tratados:** imágenes de platos de comida (cámara o archivo), estimaciones nutricionales, perfil nutricional seleccionado (Mantenimiento / General, Déficit calórico o Ganancia muscular) y registros del historial local de comidas.
- **Datos que no se deben guardar:** datos personales sensibles identificables (nombres reales completos, documentos de identidad, historias clínicas) ni rostros de personas.
- **Validaciones obligatorias:** validar formato (`.jpg`, `.jpeg`, `.png`), integridad de imagen y tamaño máximo de 10 MB en archivos subidos; sanitizar entradas mediante consultas SQL parametrizadas antes de guardar en SQLite; verificar que existan detecciones válidas antes de calcular proporciones o guardar en historial; y mostrar un aviso en la cámara recordando enfocar únicamente el plato de comida.
- **Servicios externos permitidos:** ninguno en tiempo de ejecución (100% local). Solo se permite acceso a internet durante la fase de instalación/descarga inicial de dependencias y pesos del modelo.
- **Manejo de secretos y credenciales:** no aplica en ejecución offline; si en el futuro se agregan credenciales, deben gestionarse mediante variables de entorno (`.env`) excluidas en `.gitignore`.

## 7. Reglas para el uso de IA

1. Leer `CONSTITUTION.md` y `PROJECT_SPEC.md` (una vez creado su borrador inicial) antes de implementar.
2. Respetar las tecnologías y restricciones aprobadas.
3. No agregar funcionalidades por iniciativa propia.
4. Solicitar aclaraciones ante contradicciones o decisiones importantes sin resolver.
5. Trabajar en una tarea verificable a la vez.
6. Explicar los archivos creados o modificados.
7. No declarar pruebas exitosas sin evidencia de ejecución.
8. Informar riesgos, limitaciones y decisiones técnicas.

## 8. Control de versiones

- **Repositorio:** `https://github.com/Andres01-my/FitFood.git`
- **Ramas:** `main` (versión estable para demo), `dev` (integración), y ramas por funcionalidad con prefijo `feat/`, `fix/` o `docs/` (ej. `feat/healthy-plate-evaluator`).
- **Commits:** Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`).
- **Revisiones:** cualquiera de los tres responsables (`Andres Mesa Yepes`, `Juan Esteban Serna Grajales` o `David Muñoz`) puede revisar y aprobar cambios antes de hacer merge a `main`, recomendando revisión cruzada para cambios estructurales.

## 9. Gestión de cambios

1. Registrar la modificación propuesta.
2. Justificarla.
3. Evaluar su impacto en especificación, plan y pruebas.
4. Obtener aprobación de al menos uno de los responsables.
5. Actualizar los archivos afectados.

*Nota:* Los ajustes menores de redacción, formato o documentación que no alteren tecnologías, restricciones ni reglas de negocio pueden aplicarse directamente mediante commits `docs:`.

| Fecha | Regla modificada | Justificación | Aprobó |
|---|---|---|---|
| 2026-11-25 | Creación inicial | Definición de reglas base del proyecto FITFOOD | Andres Esteban Mesa Yepes |
| 2026-11-26 | Resolución de ambigüedades y criterios operativos | Estandarización de persistencia (JSON + SQLite), gráficos (Plotly), validaciones (10 MB, cero detecciones, cámara), alcance de pruebas y gobernanza compartida | Andres Mesa Yepes - Juan Esteban Serna Grajales |
| 2026-11-26 | Integrantes del equipo | Se incorpora David Muñoz como tercer responsable | Andres Mesa Yepes - Juan Esteban Serna Grajales - David Muñoz |

## 10. Checklist de aprobación

- [X] Tecnologías definidas.
- [X] Principios y convenciones documentados.
- [X] Restricciones explícitas.
- [X] Seguridad y privacidad consideradas.
- [X] Reglas para la IA aprobadas.
- [X] Constitución revisada por el equipo (sujeta a la creación del borrador inicial de `PROJECT_SPEC.md`).

**Estado final:** Aprobado