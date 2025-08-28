import vol_tools
import pandas as pd

xsect_file = "istram_templates/XSECT.xlsx"

def get_xsect_rows(group_df): 
    group_value = group_df.iloc[0, 1]       
    unique_values = group_df.iloc[:, 6].unique()

    # Collect all xsect_texts in a dict for later lookup by xsect_type
    xsect_texts_dict = {}
    xsect_name_map = {}  # Map from xsect_type (int) to xsect_name (str)
    for xsect_counter, xsect_name in enumerate(unique_values, start=1):
        with open("istram_templates/XSECT_TEMPLATE.vol", "r") as infile:
            xsect_lines = infile.readlines()

        xsect_lines = vol_tools.replace_value_in_row(xsect_lines, 0, str(999), f"{group_value}")
        xsect_lines = vol_tools.replace_value_in_row(xsect_lines, 0, "X", f"{xsect_counter}")
        xsect_lines = vol_tools.replace_value_in_row(xsect_lines, 7, "XSECT_NAME", f"{xsect_name[0:-1]}")

        xsect_right_platform_index = vol_tools.find_line_index("#    Vector plataforma (Vector Zona de Proteccion en TUBERIAS) ", xsect_lines)
        xsect_left_platform_index = vol_tools.find_line_index("#    Vector plataforma (Vector Zona de Proteccion en TUBERIAS) ", xsect_lines, 1)

        if xsect_name == "CB-1_L":
            xsect_df_left = pd.read_excel(xsect_file, sheet_name=str("CB-1_L"))
            xsect_df_right = pd.read_excel(xsect_file, sheet_name=str("CB-1_R"))
            xsect_rows_left = vol_tools.get_xsect_rows(xsect_df_left)
            xsect_rows_right = vol_tools.get_xsect_rows(xsect_df_right)
        elif xsect_name == "CB-1_R":
            xsect_df_left = pd.read_excel(xsect_file, sheet_name=str("CB-1_R"))
            xsect_df_right = pd.read_excel(xsect_file, sheet_name=str("CB-1_L"))
            xsect_rows_left = vol_tools.get_xsect_rows(xsect_df_left)
            xsect_rows_right = vol_tools.get_xsect_rows(xsect_df_right)
        else:
            xsect_df = pd.read_excel(xsect_file, sheet_name=str(xsect_name))
            xsect_rows_right = vol_tools.get_xsect_rows(xsect_df)
            xsect_rows_left = vol_tools.get_xsect_rows(xsect_df)

        xsect_lines.insert(xsect_right_platform_index + 4, xsect_rows_right)
        xsect_lines.insert(xsect_left_platform_index + 5, xsect_rows_left)

        xsect_right_subras_index = vol_tools.find_line_index("#    Vector subrasante   ", xsect_lines)
        xsect_left_subras_index = vol_tools.find_line_index("#    Vector subrasante   ", xsect_lines, 1)
        
        if xsect_name == "CT-1" or xsect_name == "CC-1" or xsect_name == "CT-5" or xsect_name == "CP-1":
            xsect_subras_rows = vol_tools.get_xsect_subras_rows(pd.read_excel(xsect_file, sheet_name=f"{xsect_name}_SUBRAS"))
            xsect_lines.insert(xsect_right_subras_index + 4, xsect_subras_rows)
            xsect_lines.insert(xsect_left_subras_index + 5, xsect_subras_rows)

        elif xsect_name == "CB-1_L":
            xsect_subras_rows_right = vol_tools.get_xsect_subras_rows(pd.read_excel(xsect_file, sheet_name=f"CB-1_R_SUBRAS"))
            xsect_subras_rows_left = vol_tools.get_xsect_subras_rows(pd.read_excel(xsect_file, sheet_name=f"CB-1_L_SUBRAS"))
            xsect_lines.insert(xsect_right_subras_index + 4, xsect_subras_rows_right)
            xsect_lines.insert(xsect_left_subras_index + 5, xsect_subras_rows_left)
        elif xsect_name == "CB-1_R":
            xsect_subras_rows_right = vol_tools.get_xsect_subras_rows(pd.read_excel(xsect_file, sheet_name=f"CB-1_L_SUBRAS"))
            xsect_subras_rows_left = vol_tools.get_xsect_subras_rows(pd.read_excel(xsect_file, sheet_name=f"CB-1_R_SUBRAS"))
            xsect_lines.insert(xsect_right_subras_index + 4, xsect_subras_rows_right)
            xsect_lines.insert(xsect_left_subras_index + 5, xsect_subras_rows_left)


        xsect_text = "".join(xsect_lines) + "\n"
        xsect_texts_dict[str(xsect_counter)] = xsect_text  # Use "1", "2", ... as key
        xsect_name_map[str(xsect_counter)] = xsect_name  # Map "1"->name, "2"->name

    # Combine all xsect_texts and insert once into vol_lines
    combined_xsect_text = "".join(xsect_texts_dict.values())
    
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

    zones_texts = []
    for section in homogeneous_sections:
        with open("istram_templates/CALC_ZONES_TEMPLATE.vol", "r") as infile:
            zones_lines = infile.readlines()
        xsect_type, start, end = section
        zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "I", xsect_type)
        zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "F", xsect_type)
        zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "PKINI", f"{start:.3f}")
        zones_lines = vol_tools.replace_value_in_row(zones_lines, 0, "PKFIN", f"{end:.3f}")
        zones_texts.append("".join(zones_lines) )
    
    zones_texts = "".join(zones_texts)
    return combined_xsect_text, zones_texts