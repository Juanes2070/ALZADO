import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import os

import plant_replacement
import vol_creation
import replace_pol
import pandas as pd
import os


# === Configuración base ===
carpeta_base = os.getcwd()

# Rutas por defecto (en la misma carpeta de ejecución)
ruta_civil_defecto = os.path.join(carpeta_base, "xls_inputs/CC-T9A-TRONCO.xlsx")
ruta_xml_defecto   = os.path.join(carpeta_base, "XML/PP_CORONACION_T9A_TRONCO.xml")
ruta_cej_defecto   = os.path.join(carpeta_base, "istram_templates/NCC_T9A_250528.cej")
ruta_pol_defecto   = os.path.join(carpeta_base, "istram_templates/T9A_V2_250528.pol")
ruta_xsect_defecto = os.path.join(carpeta_base, "istram_templates/XSECT.xlsx")
ruta_resultados_defecto = os.path.join(carpeta_base, "RESULTADOS")
# Definición de entradas: etiqueta, valor por defecto, extensiones permitidas y filtros del diálogo
CAMPOS = [
    {
        "label": "Alineamientos CIVIL 3D",
        "default": ruta_civil_defecto,
        "exts": {".xlsx"},
        "filetypes": [("Archivos EXCEL", "*.xlsx"), ("Todos los archivos", "*.*")],
        "carpeta": False,
    },
    {
        "label": "Ruta XML",
        "default": ruta_xml_defecto,
        "exts": {".xml"},
        "filetypes": [("Archivos XML", "*.xml"), ("Todos los archivos", "*.*")],
        "carpeta": False,
    },
    {
        "label": "Ruta CEJ",
        "default": ruta_cej_defecto,
        "exts": {".cej"},
        "filetypes": [("Archivos CEJ", "*.cej"), ("Todos los archivos", "*.*")],
        "carpeta": False,
    },
    {
        "label": "Ruta POL",
        "default": ruta_pol_defecto,
        "exts": {".pol"},
        "filetypes": [("Archivos POL", "*.pol"), ("Todos los archivos", "*.*")],
        "carpeta": False,
    },
    {
        "label": "Ruta XSECT",
        "default": ruta_xsect_defecto,
        "exts": {".xlsx"},
        "filetypes": [("Archivos EXCEL", "*.xlsx"), ("Todos los archivos", "*.*")],
        "carpeta": False,
    },
    {
        "label": "Ruta de resultados",
        "default": ruta_resultados_defecto,
        "exts": set(),  # No aplica
        "filetypes": [],  # No aplica para carpetas
        "carpeta": True,
    },
]

# === Helpers ===
def seleccionar_archivo(entry, filetypes, titulo):
    # Intenta abrir en la carpeta actual del campo si existe
    valor = entry.get().strip()
    initialdir = carpeta_base
    if valor:
        posible_dir = valor if os.path.isdir(valor) else os.path.dirname(valor)
        if os.path.isdir(posible_dir):
            initialdir = posible_dir

    ruta = filedialog.askopenfilename(
        title=titulo,
        filetypes=filetypes,
        initialdir=initialdir
    )
    if ruta:
        entry.delete(0, tk.END)
        entry.insert(0, ruta)

def seleccionar_carpeta(entry, titulo):
    valor = entry.get().strip()
    initialdir = valor if os.path.isdir(valor) else carpeta_base
    ruta = filedialog.askdirectory(title=titulo, initialdir=initialdir)
    if ruta:
        entry.delete(0, tk.END)
        entry.insert(0, ruta)

def extension_valida(path, allowed_exts):
    if not allowed_exts:
        return True
    _, ext = os.path.splitext(path)
    return ext.lower() in allowed_exts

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

    vol_creation.create_vol_files(resultados['Alineamientos CIVIL 3D'], resultados['Ruta de resultados'], resultados['Ruta XML'])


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
app.title("Procesador de Archivos")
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
