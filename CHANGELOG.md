# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y el versionado sigue [Semantic Versioning](https://semver.org/lang/es/).

---

## [Unreleased]

### Added
- (aquí irán los cambios de la próxima versión)

### Changed
- (aquí van los cambios de comportamiento)

### Fixed
- (aquí van los arreglos de bugs)

---

## [0.5.0] - 2026-11-30

Esta versión representa un hito mayor en la arquitectura del proyecto, introduciendo el módulo de aumento de datos y estableciendo un flujo de trabajo metodológico estricto para la investigación.

### Añadido (Added)
*   **Módulo MASA (Modelo Auxiliar de Surrogación y Aumento):**
    *   Implementación de la clase base abstracta `BaseSurrogate` para futuros modelos.
    *   Integración de dos modelos surrogantes iniciales: `GPRSurrogate` (Procesos Gaussianos) y `PolynomialSurrogate` (Regresión Polinomial/Ridge).
    *   Creación de la fábrica (`factory.py`) para instanciar dinámicamente el modelo seleccionado.
    *   Generación de datasets sintéticos con opción de exportación en formato `.csv` o `.xlsx` mediante diálogo nativo.
*   **Nueva Interfaz Gráfica (UI) para MASA:**
    *   Diseño basado en "Tarjetas" (Cards) con estadísticas dinámicas del dataset (filas, columnas, nulos).
    *   Simulación de "Zona de Carga" con previsualización tabular de los datos.
    *   Lógica de "Bloqueo Suave" (Soft Block): Advertencia metodológica al intentar avanzar a la RNA con menos de 100 filas sin generar datos sintéticos previos.
*   **Selección Dinámica de Variables (X, Y):**
    *   Tanto en MASA como en el Constructor de RNA, ahora es posible cargar un archivo (CSV/Excel) y seleccionar explícitamente qué columnas corresponden a las variables independientes (X) y cuál a la variable dependiente (Y).
*   **Navegación de Flujo Secuencial:**
    *   Botones de navegación rápida ("Ir a RNA ➔", "Ir a PSO ➔") en las interfaces para guiar al usuario a través del pipeline (MASA -> RNA -> PSO).

### Cambiado (Changed)
*   **Estandarización de la UI:**
    *   Unificación del diseño de las barras inferiores de todas las pestañas (Botones de salida/limpieza a la izquierda; acciones principales y navegación a la derecha).
    *   Adaptación del tema visual al modo oscuro (DarkGrey5), reemplazando fondos blancos puros por tonos grises oscuros (`#2b2b2b`) y alertas en tonos marrones (`#3d2e1f`) para reducir la fatiga visual.
*   **Lógica del Constructor de RNA:**
    *   Separación del proceso de "Importación de archivo" y "Procesamiento de datos", permitiendo al usuario reconfigurar las variables sin tener que volver a buscar el archivo en el disco.
*   **Arquitectura del Proyecto:**
    *   Centralización de la gestión de rutas de exportación utilizando el módulo `rutas.py`.

---

## [v0.4.0] - 2026-10-07

Cuarta release. Añade el empaquetado como ejecutable portable para Windows.

### Added

#### Empaquetado
- Configuración `PSO_RNA_Suite.spec` para PyInstaller en modo `--onedir`.
- Módulo `logica/rutas.py` que centraliza las rutas de datos.
  - En desarrollo: cwd del proyecto.
  - En ejecutable: `%USERPROFILE%\PSO_RNA_Suite\`.
- `docs/PACKAGING.md` con el proceso de generación del ejecutable.
- Detección de VC++ Redistributable faltante al arrancar (R-23).

### Changed
- El buscador de modelos escanea `carpeta_datos()` en lugar del cwd.
- Todas las escrituras (`resultados_pso/`, `exportaciones/`, logs,
  historial) usan `logica/rutas.py`.
- `app.py` maneja explícitamente el caso de `window.read()` devolviendo
  `None` (compatibilidad con FreeSimpleGUI).

### Fixed
- El botón "Reentrenar" ahora sobrevive a las reconstrucciones de ventana.
- Código duplicado en el handler de carga de modelo RNA.

### Docs
- `docs/RISKS.md`: nuevo riesgo R-23 (VC++ Redistributable) y R-22
  (mantenimiento de PySimpleGUI 6.x). R-01 reformulada.

### Removed
- Ninguno.

## [v0.3.1] - 2026-10-06

Migración de PySimpleGUI a FreeSimpleGUI para eliminar el riesgo de
licencia (R-01) y garantizar mantenimiento activo (R-22).

### Changed
- Todas las importaciones de `PySimpleGUI` reemplazadas por `FreeSimpleGUI`.
- `pyproject.toml`: `PySimpleGUI` reemplazado por `FreeSimpleGUI`.
- Documentación actualizada (RISKS, CONSTRAINTS, ARCHITECTURE).

### Fixed
- Sin cambios funcionales. La migración es transparente para el usuario.

## [v0.3.0] - 2026-10-XX

Tercera release. Cierra el ciclo RNA ↔ PSO con reentrenamiento directo
y migra los formatos de importación/exportación a Excel.

### Added

#### Migración a Excel
- Módulo `logica/io_tablas.py` con detección automática de formato.
- Exportación en `.xlsx` por defecto en todos los flujos.
- Importación acepta `.xlsx` y `.csv` (compatibilidad hacia atrás).
- Dependencia `openpyxl>=3.1`.

#### Reentrenamiento desde el PSO
- Bloque `origen` en `config.json` con los metadatos del entrenamiento
  (modo, función, arquitectura, épocas, batch).
- Botón "Reentrenar con estos datos" en el tab PSO.
- Handoff automático al tab RNA con el formulario precargado.
- Advertencia de conflicto entre la función simbólica actual y la del
  modelo cargado.
- Popup informativo si el modelo se entrenó con datos importados.

#### Silenciado de TensorFlow
- `TF_CPP_MIN_LOG_LEVEL=3`, `TF_ENABLE_ONEDNN_OPTS=0` y
  `ABSL_LOGGING_VERBOSITY=3` en `app.py`.
- Elimina los warnings de absl y oneDNN de la consola.

### Changed
- Botones del panel RNA en layout 2×2: cargar/quitar en fila 1,
  editar/reentrenar en fila 2.
- `Hibrido.cargar_funcion_prediccion` devuelve ahora 5 valores
  (añade `origen`).

### Docs
- `docs/RISKS.md`: nuevo riesgo R-21.
- `docs/WORKFLOWS.md`: flujo de reentrenamiento (pendiente de añadir).

### Fixed
- Sin cambios funcionales.

## [v0.2.0] - 2026-10-05

Segunda release. Consolida la base técnica del proyecto con tests,
logging persistente e historial de ejecuciones.

### Added

#### Tests
- Suite de 52 tests con `pytest`:
  - Parser de función objetivo (24 tests).
  - Clase `partícula` (6 tests).
  - Motor del enjambre (9 tests).
  - Módulo de logging (7 tests).
  - Módulo de historial (6 tests).
- Configuración en `pyproject.toml` con marcadores `slow` e `integration`.

#### Logging estructurado
- Módulo `logica/logging_config.py` con doble salida (archivo + GUI).
- Un archivo de log por operación en `resultados_pso/logs/`.
- Configuración externa en `logging_config.json` con fallback silencioso.
- Silenciado de loggers ruidosos (TensorFlow, matplotlib, absl).
- Variable de entorno `PSO_LOG_LEVEL` para ajustar nivel en runtime.

#### Historial de ejecuciones
- Módulo `logica/historial.py` con persistencia JSON.
- Tope de 200 entradas con descarte de las más antiguas.
- Tabla colapsable en el tab Resultados con las últimas 20 ejecuciones.
- Restauración de parámetros con doble clic sobre una fila.
- Exportación del historial a CSV.
- Registro automático al terminar cada PSO exitoso.

#### Documentación
- Índice de documentación en el README.
- Sección "Tests" en el README.
- `pyrightconfig.json` para análisis estático consistente.

### Changed
- `PSO_MV/Enjambre_M.py` expone `tiempo_total` como atributo.
- Los layouts de PSO y Resultados usan prefijos de claves sin guiones
  internos para evitar ambigüedad entre versiones de PySimpleGUI.

### Fixed
- Persistencia del texto informativo del modelo RNA tras `REBUILD`.
- Simetría entre exportación e importación del CSV de parámetros.
- Colisión de claves entre `res-HISTORIAL-` y `res-HIST-CONT-`.
- Eliminado el log duplicado por iteración en el enjambre.
- Recorte de botones del historial en resoluciones bajas.

### Docs
- `docs/ARCHITECTURE.md`: estructura estática del proyecto.
- `docs/WORKFLOWS.md`: flujos operativos paso a paso.
- `docs/CONSTRAINTS.md`: reglas, dominios, decisiones de diseño.
- `docs/RISKS.md`: 20 riesgos catalogados con matriz y plan de mitigación.

### Removed
- Ninguno.

---

## [v0.1.0] - 2026-09-28

Primera versión funcional de la suite **PSO + RNA**.

### Added

#### Interfaz general
- Ventana única con `TabGroup` y tres pestañas intercambiables:
  - **Optimizador PSO**
  - **Constructor RNA**
  - **Resultados**
- Enrutamiento de eventos por prefijo (`pso-`, `rna-`, `res-`) desde `app.py`.
- Estado compartido entre pestañas (`estado.py`).

#### Optimizador PSO
- Función objetivo simbólica con parser seguro (`ast`).
- Función objetivo basada en modelo de red neuronal exportado.
- Panel de **progreso en vivo**: barra + porcentaje + mejor valor por iteración.
- Controles avanzados (inercia, coeficientes cognitivo/social, parada temprana).
- Límites por variable con scroll vertical.
- Importación/exportación de parámetros en CSV.
- Edición del bloque `pso` del `config.json` del modelo RNA cargado.
- Guardado automático del historial en `resultados_pso/Historial_Enjambre.csv`.
- Callback `iteracion_callback` en `Enjambre_M.optimizar()` para retroalimentación.

#### Constructor RNA
- Dataset sintético a partir de una función matemática y límites.
- Dataset importado desde CSV.
- Entrenamiento con Keras/TensorFlow (capas, neuronas, activación configurables).
- Gráfica de pérdida (entrenamiento vs validación) en vivo.
- Validación por predicción manual.
- Exportación del modelo en 4 archivos:
  - `modelo.keras`
  - `scaler_x.save`
  - `scaler_y.save`
  - `config.json` (con límites, columnas y parámetros PSO sugeridos)

#### Resultados
- Multiline de salida y canvas de gráfica en dos columnas.
- Botón **Guardar gráfica (PNG)** → `resultados_pso/grafica_enjambre.png` a 150 dpi.
- Botón **Limpiar salida** para vaciar el multiline.
- Persistencia de la figura entre reconstrucciones de ventana.

#### Integración RNA ↔ PSO
- El tab PSO detecta y carga un modelo exportado desde el tab RNA.
- Autorelleno de `NP`, `NI`, `OPT`, `NV`, límites y controles avanzados
  a partir del bloque `pso` del `config.json`.
- Botón **Quitar modelo** para volver a la función simbólica.

### Changed
- `PSO_MV/Enjambre_M.py` acepta el parámetro `carpeta_salida` y guarda el CSV
  de historial en `resultados_pso/` (antes: directorio de trabajo).
- `PSO_MV/Enjambre_M.py` acepta `iteracion_callback` para notificar progreso.

### Fixed
- Eliminada la colisión de claves entre los layouts de PSO y RNA mediante prefijos.
- Corregido el uso de `sp.pin` (reemplazado por `sp.Column` con `key` para
  compatibilidad con versiones antiguas de PySimpleGUI).

---

[v0.1.0]: https://github.com/teniapc07-debug/pso-rna-suite.git/releases/tag/v0.1.0