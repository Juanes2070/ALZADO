import os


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

def get_campos():
    return CAMPOS