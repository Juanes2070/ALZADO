import plant_replacement
import vol_creation
import pandas as pd
import os

xml_path = r'XML\PP_CORONACION_T9A_TRONCO.xml'

vol_output_dir = "vol_outputs"
os.makedirs(vol_output_dir, exist_ok=True)

civil_output_df = pd.read_excel("xls_inputs/CC-T9A-TRONCO.xlsx")
main_cej_file = "istram_templates/NCC_T9A_250528.cej"
main_output_cej_file = "istram_outputs/T9A_PLAN_REPLACEMENT.cej"

plant_replacement.replace_axis(civil_output_df, main_cej_file, main_output_cej_file, xml_path)
vol_creation.create_vol_files(civil_output_df, vol_output_dir, xml_path)

