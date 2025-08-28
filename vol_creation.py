import pandas as pd
import vol_tools
import os
import xml_to_cej
import xsect_creation

def create_vol_files(civ_xls, general_dir, xml_path):

    output_dir = os.path.join(general_dir, "vol_outputs")
    os.makedirs(output_dir, exist_ok=True)

    df = pd.read_excel(civ_xls)
    cej_dataframe = xml_to_cej.get_cej_dataframe(xml_path)

    # Assuming the second column is at index 1
    group_col = df.columns[1]

    # Create output directory if needed

    for group_value, group_df in df.groupby(group_col):
        # Create a new .vol file for each group
        output_filename = os.path.join(output_dir, f"ISPOL{group_value}.vol")
        leg_name = group_df.iloc[0, 0]
        
        # Read the content of "MUESTRA.vol"
        with open("istram_templates/GENERAL_VOL_TEMPLATE.vol", "r") as infile:
            vol_lines = infile.readlines()

        rasantes_index = vol_tools.find_line_index("# RASANTES", vol_lines)
        anchos_der_index = vol_tools.find_line_index("# ANCHOS(DERECHA) DE LAS CALZADAS PRINCIPALES", vol_lines)
        acuerdos_index = vol_tools.find_line_index("# Acuerdos(0=Kv 1=Radio) Nombre", vol_lines)
        mediana_index = vol_tools.find_line_index("#  Longitudinal  MEDIANA", vol_lines)
        tramos_calc_index = vol_tools.find_line_index("# 1 TRAMOS DE CALCULO", vol_lines)

        pk_rows = vol_tools.get_pk_rows(group_df)

        vol_lines = vol_tools.replace_value_in_row(vol_lines, rasantes_index + 4, str(999),f"{group_value}")
        vol_lines = vol_tools.replace_value_in_row(vol_lines, anchos_der_index + 4, str(999),f"{group_value}")
        
        
        vol_lines.insert(acuerdos_index+6,pk_rows)
        vol_lines.insert(mediana_index+5,pk_rows)

        combined_xsect_text, zones_texts = xsect_creation.get_xsect_rows(group_df)

        vol_lines.insert(tramos_calc_index + 2, combined_xsect_text)
        vol_lines.insert(tramos_calc_index + 8, "".join(zones_texts))

        # Insert coordinates from the cej_dataframe
        coords_text = cej_dataframe[cej_dataframe['name'] == leg_name]['istram_text'].values[0].split("\n")
        coords_rows = vol_tools.extract_coords_from_textfile(coords_text)

        pk_row_index = vol_tools.find_line_index("# ALINEACIONES EN PLNTA", vol_lines)
        end_pk = group_df.iloc[-1, 4]
        start_pk = cej_dataframe[cej_dataframe['name'] == leg_name]['staStart'].values[0]
        number_of_segments = len(cej_dataframe[cej_dataframe['name'] == leg_name]['segments'].values[0])
        last_pk_row = f"  VER 1019 {number_of_segments:.0f} {start_pk:.6f} {end_pk:.6f} 32718\n"
        vol_lines.insert(pk_row_index + 4, last_pk_row)

        #coords_rows = vol_tools.get_coords_rows(group_df)
        vol_lines.insert(pk_row_index + 7, coords_rows)

        with open(output_filename, "w", encoding="utf-8") as outfile:
            outfile.writelines(vol_lines)
        
    