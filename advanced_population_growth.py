import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
import tkinter as tk
from tkinter import messagebox, filedialog
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import json
import csv
from fpdf import FPDF

# Modelo de crecimiento logístico con factores adicionales
def logistic_growth(P, t, r, K, seasonal_factor, immigration_rate):
    K_t = K * (1 + seasonal_factor * np.sin(2 * np.pi * t / 365))
    dPdt = r * P * (1 - P / K_t) + immigration_rate
    return dPdt

# Método de Euler para comparación numérica
def euler_method(f, P0, t, r, K, seasonal_factor, immigration_rate):
    P_values = [P0]
    dt = t[1] - t[0]
    P = P0
    for i in range(1, len(t)):
        dPdt = f(P, t[i-1], r, K, seasonal_factor, immigration_rate)
        P += dPdt * dt
        P_values.append(P)
    return np.array(P_values)

# Actualizar gráfica según los parámetros ingresados por el usuario
def update_plot():
    try:
        r = float(entry_r.get())
        K = float(entry_K.get())
        P0 = float(entry_P0.get())
        seasonal_factor = float(entry_seasonal.get())
        immigration_rate = float(entry_immigration.get())
        noise_intensity = float(entry_noise.get())

        if r <= 0 or K <= 0 or P0 <= 0:
            messagebox.showerror("Entrada inválida", "La tasa de crecimiento, la capacidad de carga y la población inicial deben ser valores positivos.")
            return

        t = np.linspace(0, 1000, 1000)
        P_odeint = odeint(logistic_growth, P0, t, args=(r, K, seasonal_factor, immigration_rate))
        P_euler = euler_method(logistic_growth, P0, t, r, K, seasonal_factor, immigration_rate)
        P_stochastic = P_odeint.flatten() + np.random.normal(0, noise_intensity * P_odeint.flatten(), len(t))

        ax.clear()
        ax.plot(t, P_odeint, label='Método Odeint', color='blue')
        ax.plot(t, P_euler, label='Método de Euler', linestyle='--', color='green')
        ax.plot(t, P_stochastic, label='Con Ruido Estocástico', linestyle=':', color='red')
        ax.set_xlabel('Tiempo (días)')
        ax.set_ylabel('Tamaño de la Población')
        ax.set_title('Modelo de Crecimiento Poblacional Avanzado')
        ax.legend()
        ax.grid()
        canvas.draw()

        # Actualizar el texto descriptivo
        description_text = (
            f"La gráfica muestra la dinámica del crecimiento poblacional utilizando los siguientes modelos:\n\n"
            f"1. **Método Odeint (Línea Azul):** Resuelve la ecuación de crecimiento logístico mediante un método numérico de alta precisión.\n\n"
            f"2. **Método de Euler (Línea Verde Discontinua):** Un método numérico más simple para aproximar la solución.\n\n"
            f"3. **Ruido Estocástico (Línea Roja Punteada):** Introduce aleatoriedad en el modelo de población.\n\n"
            f"Con los parámetros actuales:\n- Tasa de Crecimiento (r): {r}\n- Capacidad de Carga (K): {K}\n- Población Inicial (P0): {P0}\n"
            f"- Factor de Variación Estacional: {seasonal_factor}\n- Tasa de Inmigración: {immigration_rate}\n"
            f"El modelo ayuda a visualizar cómo cambia la población a lo largo del tiempo, influenciada por el crecimiento natural, las variaciones estacionales, la inmigración y la aleatoriedad."
        )
        description_box.delete(1.0, tk.END)
        description_box.insert(tk.END, description_text)

        # Almacenar los resultados actuales de la simulación para exportación
        global current_simulation_data
        current_simulation_data = {
            'time': t,
            'odeint': P_odeint.flatten(),
            'euler': P_euler.flatten(),
            'stochastic': P_stochastic.flatten()
        }
    except ValueError:
        messagebox.showerror("Entrada inválida", "Por favor, ingrese valores numéricos válidos.")

# Zoom con la rueda del ratón sobre la gráfica
def on_scroll(event):
    if event.inaxes is None:
        return
    x_min, x_max = ax.get_xlim()
    y_min, y_max = ax.get_ylim()
    zoom_factor = 1.15
    if event.button == 'up':        # acercar
        scale = 1 / zoom_factor
    else:                           # alejar
        scale = zoom_factor
    x_center = event.xdata
    y_center = event.ydata
    ax.set_xlim([x_center - (x_center - x_min) * scale,
                 x_center + (x_max - x_center) * scale])
    ax.set_ylim([y_center - (y_center - y_min) * scale,
                 y_center + (y_max - y_center) * scale])
    canvas.draw()

# Guardar parámetros en un archivo JSON elegido por el usuario
def save_parameters():
    file_path = filedialog.asksaveasfilename(
        title="Guardar parámetros como...",
        defaultextension='.json',
        filetypes=[('Archivos JSON', '*.json'), ('Todos los archivos', '*.*')]
    )
    if not file_path:   # el usuario canceló el diálogo
        return
    params = {
        "r": entry_r.get(),
        "K": entry_K.get(),
        "P0": entry_P0.get(),
        "seasonal_factor": entry_seasonal.get(),
        "immigration_rate": entry_immigration.get(),
        "noise_intensity": entry_noise.get()
    }
    try:
        with open(file_path, 'w') as f:
            json.dump(params, f, indent=4)
        messagebox.showinfo("Guardado", f"Parámetros guardados exitosamente en:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error al guardar", f"No se pudo guardar el archivo:\n{e}")

# Cargar parámetros desde un archivo JSON seleccionado por el usuario
def load_parameters():
    file_path = filedialog.askopenfilename(
        title="Seleccionar archivo de parámetros",
        filetypes=[('Archivos JSON', '*.json'), ('Todos los archivos', '*.*')]
    )
    if not file_path:   # el usuario canceló el diálogo
        return
    try:
        with open(file_path, 'r') as f:
            params = json.load(f)
        entry_r.delete(0, tk.END)
        entry_r.insert(0, params['r'])
        entry_K.delete(0, tk.END)
        entry_K.insert(0, params['K'])
        entry_P0.delete(0, tk.END)
        entry_P0.insert(0, params['P0'])
        entry_seasonal.delete(0, tk.END)
        entry_seasonal.insert(0, params['seasonal_factor'])
        entry_immigration.delete(0, tk.END)
        entry_immigration.insert(0, params['immigration_rate'])
        entry_noise.delete(0, tk.END)
        entry_noise.insert(0, params['noise_intensity'])
        update_plot()
        messagebox.showinfo("Cargado", "Parámetros cargados exitosamente.")
    except Exception as e:
        messagebox.showerror("Error al cargar", f"No se pudo leer el archivo seleccionado:\n{e}")

# Exportar la gráfica actual y la descripción a un archivo PDF
def export_to_pdf():
    try:
        file_path = filedialog.asksaveasfilename(defaultextension='.pdf', filetypes=[('Archivos PDF', '*.pdf')])
        if file_path:
            fig.savefig(file_path)
            pdf = FPDF()
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(200, 10, 'Modelo de Crecimiento Poblacional', 0, 1, 'C')
            pdf.set_font('Arial', '', 12)
            description = description_box.get("1.0", tk.END)
            pdf.multi_cell(0, 10, description)
            pdf.output(file_path)
            messagebox.showinfo("Exportado", "La gráfica y la descripción se exportaron exitosamente al PDF.")
    except Exception as e:
        messagebox.showerror("Error al exportar", f"No se pudo exportar: {e}")

# Guardar datos de simulación en un archivo CSV
def save_simulation_data():
    try:
        file_path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('Archivos CSV', '*.csv')])
        if file_path:
            with open(file_path, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Tiempo', 'Odeint', 'Euler', 'Estocástico'])
                for i in range(len(current_simulation_data['time'])):
                    writer.writerow([current_simulation_data['time'][i], current_simulation_data['odeint'][i],
                                     current_simulation_data['euler'][i], current_simulation_data['stochastic'][i]])
            messagebox.showinfo("Guardado", "Los datos de simulación se guardaron exitosamente en el CSV.")
    except Exception as e:
        messagebox.showerror("Error al guardar", f"No se pudieron guardar los datos de simulación: {e}")

# Limpiar todos los campos de entrada, la gráfica y la descripción
def clear_all():
    for entry in [entry_r, entry_K, entry_P0, entry_seasonal, entry_immigration, entry_noise]:
        entry.delete(0, tk.END)
    ax.clear()
    ax.set_xlabel('Tiempo (días)')
    ax.set_ylabel('Tamaño de la Población')
    ax.set_title('Modelo de Crecimiento Poblacional Avanzado')
    ax.grid()
    canvas.draw()
    description_box.delete(1.0, tk.END)
    description_box.insert(
        tk.END,
        "La descripción de la gráfica aparecerá aquí luego de actualizar la simulación."
    )

# ── Crear interfaz gráfica ──────────────────────────────────────────────────
root = tk.Tk()
root.title("Modelo de Crecimiento Poblacional")
root.resizable(True, True)

# Marco raíz horizontal que contiene los tres paneles
main_frame = tk.Frame(root)
main_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

# ── Panel IZQUIERDO: parámetros de entrada y botones ───────────────────────
left_frame = tk.LabelFrame(
    main_frame, text="Parámetros de Simulación",
    padx=14, pady=14, font=("Arial", 10, "bold")
)
left_frame.pack(side=tk.LEFT, fill=tk.Y, anchor='n', padx=(0, 6))

# Etiquetas y campos de entrada
param_labels = [
    ("Tasa de Crecimiento (r):", "entry_r"),
    ("Capacidad de Carga (K):",  "entry_K"),
    ("Población Inicial (P0):",  "entry_P0"),
    ("Factor Estacional:",       "entry_seasonal"),
    ("Tasa de Inmigración:",     "entry_immigration"),
    ("Intensidad del Ruido:",    "entry_noise"),
]

_entries = {}
for i, (lbl, key) in enumerate(param_labels):
    tk.Label(left_frame, text=lbl, anchor='e').grid(
        row=i, column=0, sticky='e', pady=5, padx=(0, 8))
    e = tk.Entry(left_frame, width=14)
    e.grid(row=i, column=1, pady=5)
    _entries[key] = e

entry_r           = _entries["entry_r"]
entry_K           = _entries["entry_K"]
entry_P0          = _entries["entry_P0"]
entry_seasonal    = _entries["entry_seasonal"]
entry_immigration = _entries["entry_immigration"]
entry_noise       = _entries["entry_noise"]

# Separador visual
tk.Frame(left_frame, height=10).grid(row=6, columnspan=2)

# Botones de acción apilados verticalmente
btn_style = dict(width=22, pady=5)
tk.Button(left_frame, text="Actualizar Gráfica",
          command=update_plot,          **btn_style).grid(row=7,  column=0, columnspan=2, pady=(0, 6))
tk.Button(left_frame, text="Guardar Parámetros",
          command=save_parameters,      **btn_style).grid(row=8,  column=0, columnspan=2, pady=3)
tk.Button(left_frame, text="Cargar Parámetros",
          command=load_parameters,      **btn_style).grid(row=9,  column=0, columnspan=2, pady=3)
tk.Button(left_frame, text="Exportar a PDF",
          command=export_to_pdf,        **btn_style).grid(row=10, column=0, columnspan=2, pady=3)
tk.Button(left_frame, text="Guardar Datos en CSV",
          command=save_simulation_data, **btn_style).grid(row=11, column=0, columnspan=2, pady=3)

# Separador visual antes del botón de limpieza
tk.Frame(left_frame, height=6).grid(row=12, columnspan=2)
tk.Button(left_frame, text="🗑  Limpiar Campos",
          command=clear_all, **btn_style,
          fg="white", bg="#c0392b",
          activebackground="#e74c3c", activeforeground="white").grid(row=13, column=0, columnspan=2, pady=(0, 3))

# ── Panel CENTRAL: gráfica + barra de herramientas con zoom ───────────────
center_frame = tk.Frame(main_frame)
center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

fig, ax = plt.subplots(figsize=(8, 6))
canvas = FigureCanvasTkAgg(fig, master=center_frame)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# Barra de herramientas nativa de matplotlib:
#   incluye Inicio, Atrás, Adelante, Desplazar (pan) y Zoom por selección
toolbar = NavigationToolbar2Tk(canvas, center_frame)
toolbar.update()

# Zoom adicional con la rueda del ratón (centrado en el cursor)
canvas.mpl_connect('scroll_event', on_scroll)

# ── Panel DERECHO: descripción del modelo ─────────────────────────────────
right_frame = tk.LabelFrame(
    main_frame, text="Descripción del Modelo",
    padx=14, pady=14, font=("Arial", 10, "bold")
)
right_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(6, 0))

scrollbar = tk.Scrollbar(right_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

description_box = tk.Text(
    right_frame, height=30, width=40, wrap=tk.WORD,
    yscrollcommand=scrollbar.set
)
description_box.pack(fill=tk.BOTH, expand=True)
description_box.insert(
    tk.END,
    "La descripción de la gráfica aparecerá aquí luego de actualizar la simulación."
)
scrollbar.config(command=description_box.yview)

root.mainloop()