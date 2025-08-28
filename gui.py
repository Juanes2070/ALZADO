from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import os

from gui_helpers import *
import gui_default

import plant_replacement
import vol_creation
import replace_pol
import pandas as pd
import os

CAMPOS = gui_default.get_campos()

def ejecutar():
    errores = []
    resultados = {}

    # Validación: existencia y extensión
    for campo in CAMPOS:
        label = campo["label"]
        is_folder = campo["carpeta"]
        allowed_exts = campo["exts"]
        path = ENTRIES[label].get().strip()

        if not path:
            errores.append(f"• {label}: vacío.")
            continue

        if is_folder:
            if not os.path.isdir(path):
                errores.append(f"• {label}: la carpeta no existe → {path}")
        else:
            if not os.path.isfile(path):
                errores.append(f"• {label}: el archivo no existe → {path}")
            elif not extension_valida(path, allowed_exts):
                errores.append(
                    f"• {label}: extensión inválida ({os.path.splitext(path)[1] or 'sin extensión'}). "
                    f"Permitidas: {', '.join(sorted(allowed_exts))}"
                )

        resultados[label] = path

    if errores:
        messagebox.showerror(
            "Errores de validación",
            "Corrige lo siguiente antes de ejecutar:\n\n" + "\n".join(errores)
        )
        return

    # Si todo está OK
    print("Rutas validadas:")
    for k, v in resultados.items():
        print(f"- {k}: {v}")
    #messagebox.showinfo("Ejecución", "Validación correcta. Iniciando proceso...")

    vol_folder = os.path.join(resultados['Ruta de resultados'], "VOL_FILES")

    vol_creation.create_vol_files(resultados['Alineamientos CIVIL 3D'], vol_folder, resultados['Ruta XML'])
    plant_replacement.replace_axis(resultados['Alineamientos CIVIL 3D'], resultados['Ruta CEJ'], resultados['Ruta de resultados'], resultados['Ruta XML'])
    replace_pol.replace_pol_file(resultados['Ruta POL'], resultados['Ruta de resultados'], vol_folder)

def mostrar_ayuda():
    mensaje = (
        "Instrucciones:\n\n"
        "- Alineamientos CIVIL 3D: Selecciona un archivo .dwg.\n"
        "- Ruta XML: Selecciona un archivo .xml.\n"
        "- Ruta CEJ: Selecciona un archivo .cej.\n"
        "- Ruta POL: Selecciona un archivo .pol.\n"
        "- Ruta XSECT: Selecciona un archivo .xsect.\n"
        "- Ruta de resultados: Selecciona la carpeta donde guardarás los resultados.\n\n"
        "El botón 'Ejecutar' validará la existencia de cada ruta y la extensión correcta."
    )
    messagebox.showinfo("Ayuda", mensaje)

# === Ventana principal ===
app = ttk.Window(themename="darkly")
app.title("C3D to ISTRAM Tool")
app.geometry("450x320")
app.resizable(False, False)

# Título
ttk.Label(
    app, text="Selecciona las rutas de los archivos",
    font=("Segoe UI", 12, "bold")
).grid(row=0, column=0, columnspan=3, pady=8)

# Entradas con grid
ENTRIES = {}  # dict: label -> Entry
for i, campo in enumerate(CAMPOS, start=1):
    etiqueta = campo["label"]
    por_defecto = campo["default"]

    ttk.Label(app, text=etiqueta, font=("Segoe UI", 9)).grid(
        row=i, column=0, padx=10, pady=5, sticky="w"
    )

    entry = ttk.Entry(app, width=35)
    entry.insert(0, por_defecto)
    entry.grid(row=i, column=1, padx=5, pady=5, sticky="we")
    ENTRIES[etiqueta] = entry

    if campo["carpeta"]:
        ttk.Button(
            app, text="Buscar",
            command=lambda e=entry: seleccionar_carpeta(e, "Seleccionar carpeta de resultados")
        ).grid(row=i, column=2, padx=5, pady=5, sticky="e")
    else:
        filtros = campo["filetypes"]
        titulo = f"Seleccionar {etiqueta}"
        ttk.Button(
            app, text="Buscar",
            command=lambda e=entry, f=filtros, t=titulo: seleccionar_archivo(e, f, t)
        ).grid(row=i, column=2, padx=5, pady=5, sticky="e")

# Botones inferiores (Ejecutar + Ayuda)
frame_botones = ttk.Frame(app)
frame_botones.grid(row=len(CAMPOS) + 1, column=0, columnspan=3, pady=10)

btn_ejecutar = ttk.Button(frame_botones, text="Ejecutar", bootstyle=SUCCESS, command=ejecutar)
btn_ejecutar.pack(side="left", padx=10)

btn_ayuda = ttk.Button(frame_botones, text="Ayuda", bootstyle=INFO, command=mostrar_ayuda)
btn_ayuda.pack(side="left", padx=10)

# Ejecutar app
app.mainloop()
