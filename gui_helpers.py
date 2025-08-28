import tkinter as tk
from tkinter import filedialog
import os

carpeta_base = os.getcwd()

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

