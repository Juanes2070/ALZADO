import os
import re


def replace_pol_file(pol_path, output_folder, vol_outputs_dir):
    # Read .pol file
    with open(pol_path, encoding="latin1") as f:
        pol_lines = f.readlines()

    # Read vol_outputs files
    vol_files = [f for f in os.listdir(vol_outputs_dir) if f.lower().endswith('.vol')]

    # Build a dict: axis_number -> filename
    axis_files = {}
    for fname in vol_files:
        match = re.search(r'(\d+)', fname)
        if match:
            axis = int(match.group(1))
            axis_files[axis] = fname

    # Find VOL section
    vol_start = None
    for i, line in enumerate(pol_lines):
        if line.strip().startswith("#    VOL"):
            vol_start = i
            break

    if vol_start is None:
        raise Exception("VOL section not found")

    # Find where VOL section ends
    vol_end = None
    for i in range(vol_start+2, len(pol_lines)):
        if pol_lines[i].startswith("#"):
            vol_end = i
            break
    if vol_end is None:
        vol_end = len(pol_lines)

    # Prepare new VOL section lines
    vol_section = pol_lines[vol_start:vol_end]
    new_vol_section = []
    axes_done = set()

    i = 0
    while i < len(vol_section):
        line = vol_section[i]
        vola_match = re.match(r"\s*VOLA\s+(\d+)", line)
        if vola_match:
            axis = int(vola_match.group(1))
            new_vol_section.append(line)
            j = i + 1
            # Collect any existing VOL/VOLV lines for this axis
            existing_vol = None
            existing_volv = None
            while j < len(vol_section):
                next_line = vol_section[j]
                if re.match(r"\s*VOL\s+%d\b" % axis, next_line):
                    existing_vol = next_line
                    j += 1
                elif re.match(r"\s*VOLV\s+%d\b" % axis, next_line):
                    existing_volv = next_line
                    j += 1
                elif re.match(r"\s*VOLA\s+\d+", next_line):
                    break
                else:
                    break
            if axis in axis_files:
                # Replace with new VOL/VOLV lines
                fname = axis_files[axis]
                new_vol_section.append(f"   VOL   {axis} {fname}\n")
                new_vol_section.append(f"   VOLV  {axis}    1 {fname}\n")
                axes_done.add(axis)
            else:
                # Keep existing VOL/VOLV lines (if any)
                if existing_vol:
                    new_vol_section.append(existing_vol)
                if existing_volv:
                    new_vol_section.append(existing_volv)
            i = j
            continue
        else:
            new_vol_section.append(line)
            i += 1

    # Add new axes not present in original section
    for axis, fname in axis_files.items():
        if axis not in axes_done:
            new_vol_section.append(f"   VOLA  {axis} 1\n")
            new_vol_section.append(f"   VOL   {axis} {fname}\n")
            new_vol_section.append(f"   VOLV  {axis}    1 {fname}\n")

    # Replace in pol_lines
    pol_lines = pol_lines[:vol_start] + new_vol_section + pol_lines[vol_end:]

    # Write back
    input_pol = os.path.basename(pol_path)
    output_pol = os.path.join(output_folder, f"{os.path.splitext(input_pol)[0]}_U.pol")
    with open(output_pol, "w", encoding="latin1") as f:
        f.writelines(pol_lines)
