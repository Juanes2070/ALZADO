import pandas as pd
import vol_tools
from xml_to_cej import get_cej_dataframe



def replace_axis(df, main_cej_file, output_filename, xml_path):

    grouped = df.groupby(df.columns[0])
    with open(main_cej_file, "r") as main_file:
        main_lines = main_file.readlines()
    for group_name, group_df in grouped:
        axis = group_df.iloc[0, 1]
        axis_index = vol_tools.find_line_index(f" EJE     {axis}", main_lines)
        name_line = main_lines[axis_index]
        name_parts = name_line.split()
        name_parts[3]=str(1)
        name_parts[0]=" EJE"
        if len(name_parts) == 4:
            name_parts.append(group_name)
        else:
            name_parts[4]=group_name
        main_lines[axis_index] = "    ".join(name_parts) + "\n"
        # Find indices of lines starting with '#' after axis_index
        hash_indices_main = [i for i, line in enumerate(main_lines) if line.strip().startswith("#") and i > axis_index]

        # Ensure there are at least two such indices
        if len(hash_indices_main) >= 2:
            del main_lines[hash_indices_main[5]+1:hash_indices_main[6]]

        cej_dataframe = get_cej_dataframe(xml_path)
        coordinates = cej_dataframe[cej_dataframe['name'] == group_name]['istram_text'].values[0]
        main_lines.insert(hash_indices_main[5]+1, coordinates)

    with open(output_filename, "w") as outfile: 
        outfile.writelines(main_lines)


    



