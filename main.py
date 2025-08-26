import plant_replacement
import vol_creation
import pandas as pd
import os


vol_output_dir = "vol_outputs"
os.makedirs(vol_output_dir, exist_ok=True)

civil_output_df = pd.read_excel("CC-T9A-TRONCO.xlsx")
main_cej_file = "NCC_T9A_250528.cej"
main_output_cej_file = "T9A_PLAN_REPLACEMENT.cej"

plant_replacement.replace_axis(civil_output_df, main_cej_file, main_output_cej_file)
vol_creation.create_vol_files(civil_output_df, vol_output_dir)



