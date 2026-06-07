# Modelo-Crecimiento-Poblacional

Aplicación de escritorio para simular y visualizar modelos avanzados de crecimiento poblacional. 
![Image_alt](https://github.com/FedeJGM/Modelo-Crecimiento-Poblacional/blob/5f1be065d7d94f6beeeff27b5db27d0f74e343c5/assets/app-python-ecuaciones.png)

Implementa un modelo logístico con variación estacional, término de inmigración y ruido estocástico; compara soluciones numéricas (SciPy odeint y método de Euler) y provee una interfaz interactiva (Tkinter) para explorar parámetros, exportar resultados y guardar/cargar configuraciones.

---

## Tabla de Contenidos

- [Características](#características)
- [Tecnologías](#tecnologías)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Uso](#uso)
- [Parámetros por defecto](#parámetros-por-defecto)
- [Exportar y Guardar](#exportar-y-guardar)
- [Arquitectura y funciones principales](#arquitectura-y-funciones-principales)
- [Validaciones y mensajes de error](#validaciones-y-mensajes-de-error)
- [Ejemplos de flujo rápido](#ejemplos-de-flujo-rápido)
- [Notas y limitaciones](#notas-y-limitaciones)
- [Autor](#autor)

---

## Características

- Simulación del modelo de crecimiento logístico con:
  - Variación estacional de la capacidad de carga (K).
  - Tasa de inmigración constante.
  - Ruido estocástico proporcional a la solución.
- Comparación de métodos numéricos:
  - Solución con SciPy `odeint` (alta precisión).
  - Aproximación por método de Euler.
  - Trayectoria con ruido estocástico.
- Interfaz gráfica (Tkinter) con:
  - Panel de parámetros (r, K, P0, factor estacional, inmigración, ruido).
  - Gráfica interactiva (Matplotlib embebido) con barra de herramientas.
  - Panel descriptivo que resume la simulación.
  - Zoom con rueda del ratón (centrado en el cursor).
- Exportaciones:
  - Guardado de parámetros a JSON.
  - Carga de parámetros desde JSON.
  - Exportar gráfica y descripción a PDF.
  - Guardar datos de simulación a CSV.
- Permite limpiar entradas y restablecer la vista.

---

## Tecnologías

| Categoría | Detalles |
|-----------|----------|
| Lenguaje | Python 3.8+ |
| Librerías | numpy, matplotlib, scipy, tkinter, fpdf |
| Simulación numérica | SciPy `odeint`, implementación propia de método de Euler |
| Exportación | CSV, PDF (FPDF) |
| Persistencia | JSON para parámetros |

---

## Requisitos

- Python 3.8 o superior
- pip

Paquetes (instalación recomendada):

pip:
- numpy
- matplotlib
- scipy
- fpdf

---

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/FedeJGM/Modelo-Crecimiento-Poblacional.git
cd Modelo-Crecimiento-Poblacional
```

2. Instalar dependencias:

```bash
pip install -U pip
pip install numpy matplotlib scipy fpdf
```

---

## Uso

Ejecutar la aplicación:

```bash
python advanced_population_growth.py
```

Interfaz (resumen):

- Panel izquierdo — Parámetros:
  - Tasa de Crecimiento (r)
  - Capacidad de Carga (K)
  - Población Inicial (P0)
  - Factor Estacional
  - Tasa de Inmigración
  - Intensidad del Ruido
  - Botones: Actualizar Gráfica, Guardar Parámetros, Cargar Parámetros, Exportar a PDF, Guardar CSV, Limpiar Campos
- Panel central — Gráfica de resultados:
  - Líneas: Odeint (azul), Euler (verde punteada), Estocástico (rojo puntas)
  - Barra de herramientas de Matplotlib (pan, zoom, guardar)
  - Zoom con rueda del ratón (centrado en cursor)
- Panel derecho — Descripción del modelo y parámetros usados (se actualiza al ejecutar la simulación)

Al presionar "Actualizar Gráfica" se calculan:
- Solución por `odeint`
- Aproximación por Euler
- Trayectoria con ruido estocástico (ruido multiplicativo basado en intensidad de ruido)

---

## Parámetros por defecto

Valores de ejemplo almacenados en `parametros_simulacion.json`:

```json
{"r": "0.2", "K": "1000", "P0": "100", "seasonal_factor": "0", "immigration_rate": "0", "noise_intensity": "20"}
```

Explicación:
- r: Tasa de crecimiento intrínseca.
- K: Capacidad de carga (tamaño máximo medio soportado).
- P0: Población inicial.
- seasonal_factor: Amplitud estacional que modula K (ej. 0.1 = ±10%).
- immigration_rate: Tasa de ingreso neto de individuos (constante).
- noise_intensity: % de ruido aplicado a la trayectoria (valor relativo).

---

## Exportar y Guardar

- Guardar parámetros:
  - Pulsar "Guardar Parámetros" → pide ruta → guarda JSON con claves: r, K, P0, seasonal_factor, immigration_rate, noise_intensity.
- Cargar parámetros:
  - Pulsar "Cargar Parámetros" → seleccionar JSON compatible → los campos se actualizan y la gráfica se recalcula.
- Exportar a PDF:
  - Guarda la figura actual y la descripción en un PDF usando Matplotlib + FPDF. El PDF incluye título, descripción y la imagen de la gráfica.
- Guardar datos en CSV:
  - Guarda las columnas: Tiempo, Odeint, Euler, Estocástico. Útil para análisis externo o para importar a hojas de cálculo.

---

## Arquitectura y funciones principales

Resumen de funciones clave en `advanced_population_growth.py`:

- logistic_growth(P, t, r, K, seasonal_factor, immigration_rate)
  - Implementa la ecuación diferencial logística con K(t) = K * (1 + seasonal_factor * sin(2π t / 365)) y término de inmigración.

- euler_method(f, P0, t, r, K, seasonal_factor, immigration_rate)
  - Método explícito de Euler para aproximar la solución en la malla temporal t.

- update_plot()
  - Lee entradas, valida, calcula soluciones (odeint + Euler + estocástico), actualiza la gráfica y el panel descriptivo.
  - Almacena la simulación actual en la variable global `current_simulation_data`.

- save_parameters() / load_parameters()
  - Guardado y carga de parámetros a/desde JSON mediante diálogos de archivo.

- export_to_pdf()
  - Guarda la figura y la descripción en PDF; maneja errores y notifica al usuario.

- save_simulation_data()
  - Exporta la serie temporal actual a CSV.

- on_scroll(event)
  - Implementa zoom con la rueda del ratón, centrado en el cursor.

- clear_all()
  - Limpia entradas, gráfica y descripciones.

---

## Validaciones y mensajes de error

- r, K y P0 deben ser valores numéricos positivos; si no lo son, aparece un diálogo de error y la simulación no se ejecuta.
- Al cargar JSON, se validan las claves esperadas. Si falta alguna o contiene valores inválidos, se muestra error.
- En operaciones de I/O (guardar, cargar, exportar) se capturan excepciones y se muestran mensajes amigables con el error retornado por Python.

---

## Ejemplos de flujo rápido

1. Ejecutar la app:
   - `python advanced_population_growth.py`
2. Probar la simulación con valores por defecto:
   - Dejar los campos vacíos e ingresar los valores del JSON de ejemplo o cargar `parametros_simulacion.json`.
   - Click en "Actualizar Gráfica".
3. Guardar parámetros:
   - Click en "Guardar Parámetros" → guardar `mis_parametros.json`.
4. Exportar resultados:
   - Click en "Guardar Datos en CSV" → `simulacion.csv`.
   - Click en "Exportar a PDF" → `reporte_simulacion.pdf`.

---

## Notas y limitaciones

- Uso educativo/visual: el modelo es una simplificación; para estudios científicos se recomienda validar y adaptar supuestos.
- El ruido estocástico es una adición simple; para modelado estocástico formal usar procesos estocásticos adecuados (SDEs).
- Para tiempos de simulación largos o mallas muy finas se puede requerir mayor tiempo de CPU y memoria.
- La GUI está pensada para uso local; no es una interfaz web ni multiusuario.
- Compatibilidad de tkinter puede variar según plataforma; en algunas distribuciones Linux puede requerir instalación adicional.

---

## Autor

FedeJGM

---
