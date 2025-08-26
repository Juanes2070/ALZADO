import pandas as pd
import vol_tools
import os
import xml_to_cej

def create_vol_files(df, output_dir, xml_path):
    xsect_file = "XSECT.xlsx"
    cej_dataframe = xml_to_cej.get_cej_dataframe(xml_path)

    # Assuming the second column is at index 1
    group_col = df.columns[1]

    # Create output directory if needed

    for group_value, group_df in df.groupby(group_col):
        # Create a new .vol file for each group
        output_filename = os.path.join(output_dir, f"ISPOL{group_value}.vol")
        leg_name = group_df.iloc[0, 0]
        
        # Read the content of "MUESTRA.vol"
        with open("MUESTRA.vol", "r") as infile:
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
        #TODO separate xsect process in other function and call it here
        unique_values = group_df.iloc[:, 6].unique()
        
        with open("XSECT_TEMPLATE.vol", "r") as infile:
            xsect_lines = infile.readlines()
    
        # Collect all xsect_texts in a dict for later lookup by xsect_type
        xsect_texts_dict = {}
        xsect_name_map = {}  # Map from xsect_type (int) to xsect_name (str)
        for xsect_counter, xsect_name in enumerate(unique_values, start=1):
            with open("XSECT_TEMPLATE.vol", "r") as infile:
                xsect_lines = infile.readlines()

            xsect_lines = vol_tools.replace_value_in_row(xsect_lines, 0, str(999), f"{group_value}")
            xsect_lines = vol_tools.replace_value_in_row(xsect_lines, 0, "X", f"{xsect_counter}")
            xsect_lines = vol_tools.replace_value_in_row(xsect_lines, 7, "XSECT_NAME", f"{xsect_name}")

            

            xsect_right_platform_index = vol_tools.find_line_index("#    Vector plataforma (Vector Zona de Proteccion en TUBERIAS) ", xsect_lines)
            xsect_left_platform_index = vol_tools.find_line_index("#    Vector plataforma (Vector Zona de Proteccion en TUBERIAS) ", xsect_lines, 1)

            xsect_df = pd.read_excel(xsect_file, sheet_name=str(xsect_name))
            xsect_rows = vol_tools.get_xsect_rows(xsect_df)

            xsect_lines.insert(xsect_right_platform_index + 4, xsect_rows)
            xsect_lines.insert(xsect_left_platform_index + 5, xsect_rows)

            if xsect_name == "CT-1" or xsect_name == "CC-1" or xsect_name == "CT-5" or xsect_name == "CP-1":
                xsect_right_subras_index = vol_tools.find_line_index("#    Vector subrasante   ", xsect_lines)
                xsect_left_subras_index = vol_tools.find_line_index("#    Vector subrasante   ", xsect_lines, 1)

                xsect_subras_rows = vol_tools.get_xsect_subras_rows(pd.read_excel(xsect_file, sheet_name=f"{xsect_name}_SUBRAS"))
                xsect_lines.insert(xsect_right_subras_index + 4, xsect_subras_rows)
                xsect_lines.insert(xsect_left_subras_index + 5, xsect_subras_rows)

            xsect_text = "".join(xsect_lines) + "\n"
            xsect_texts_dict[str(xsect_counter)] = xsect_text  # Use "1", "2", ... as key
            xsect_name_map[str(xsect_counter)] = xsect_name  # Map "1"->name, "2"->name

        # Combine all xsect_texts and insert once into vol_lines
        combined_xsect_text = "".join(xsect_texts_dict.values())
        vol_lines.insert(tramos_calc_index + 2, combined_xsect_text)
        

        #Calculate homogeneus sections
        # Get homogeneous sections: consecutive rows with the same xsect type
        homogeneous_sections = []
        current_type = None
        start_loc = None

        # Build a mapping from xsect_name to xsect_type ("1", "2", ...)
        name_to_type = {v: k for k, v in xsect_name_map.items()}

        for idx, row in group_df.iterrows():
            xsect_name = row.iloc[6]
            xsect_type = name_to_type.get(xsect_name)
            loc = row.iloc[2]
            end_loc = row.iloc[4]
            if xsect_type != current_type:
                if current_type is not None:
                    homogeneous_sections.append((current_type, start_loc, prev_end_loc))
                current_type = xsect_type
                start_loc = loc
            prev_end_loc = end_loc

        # Append the last section
        if current_type is not None:
            homogeneous_sections.append((current_type, start_loc, prev_end_loc))


        # Example: print sections and show corresponding xsect_text
        zones_texts = []
        for section in homogeneous_sections:
            with open("CALC_ZONES_TEMPLATE.vol", "r") as infile:
                zones_lines = infile.readlines()
            xsect_type, start, end = section
            zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "I", xsect_type)
            zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "F", xsect_type)
            zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "PKINI", f"{start:.3f}")
            zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "PKFIN", f"{end:.3f}")
            zones_texts.append("".join(zones_lines) )
        vol_lines.insert(tramos_calc_index + 8, "".join(zones_texts))

        # Read the corresponding coords file from "cej_inputs" folder
        #cej_inputs_dir = "cej_inputs"
        #coords_filename = os.path.join(cej_inputs_dir, f"{leg_name}.cej")
        #if os.path.exists(coords_filename):
            #with open(coords_filename, "r", encoding="utf-8") as coords_file:
                #coords_text = coords_file.readlines()
                #hash_indices = [i for i, line in enumerate(coords_text) if line.strip().startswith("#")]
        coords_text = cej_dataframe[cej_dataframe['name'] == leg_name]['istram_text'].values[0].split("\n")
        coords_rows = vol_tools.extract_coords_from_textfile(coords_text)
        #else:
            #print(f"Warning: Coords file '{coords_filename}' not found. Skipping coords insertion.")
            #coords_rows = ""

        pk_row_index = vol_tools.find_line_index("# ALINEACIONES EN PLNTA", vol_lines)
        #start_pk = coords_text[hash_indices[-5]+1].split()[2]
        end_pk = group_df.iloc[-1, 4]
        #number_of_segments = (hash_indices[-1]-hash_indices[-2]-1)/2
        start_pk = cej_dataframe[cej_dataframe['name'] == leg_name]['staStart'].values[0]
        number_of_segments = len(cej_dataframe[cej_dataframe['name'] == leg_name]['segments'].values[0])
        last_pk_row = f"  VER 1019 {number_of_segments:.0f} {start_pk:.6f} {end_pk:.6f} 32718\n"
        vol_lines.insert(pk_row_index + 4, last_pk_row)

        #coords_rows = vol_tools.get_coords_rows(group_df)
        vol_lines.insert(pk_row_index + 7, coords_rows)

        with open(output_filename, "w", encoding="utf-8") as outfile:
            outfile.writelines(vol_lines)
        
    