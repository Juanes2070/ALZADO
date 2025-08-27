import plant_replacement
import vol_creation
import replace_pol
import pandas as pd
import os

xml_path = r'XML\PP_CORONACION_T9A_TRONCO.xml'

vol_output_dir = "vol_outputs"
os.makedirs(vol_output_dir, exist_ok=True)

civil_output_df = pd.read_excel("xls_inputs/CC-T9A-TRONCO.xlsx")

main_cej_file = "istram_templates/NCC_T9A_250528.cej"

main_output_cej_file = "istram_outputs/T9A_PLAN_REPLACEMENT.cej"

pol_input = "istram_templates/T9A_V2_250528.pol"
pol_output = "istram_outputs/T9A_V2_250528_UPDATED.pol"

plant_replacement.replace_axis(civil_output_df, main_cej_file, main_output_cej_file, xml_path)
vol_creation.create_vol_files(civil_output_df, vol_output_dir, xml_path)
replace_pol.replace_pol_file(pol_input, pol_output, vol_output_dir)

