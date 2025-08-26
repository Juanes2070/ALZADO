import pandas as pd

def find_line_index(search_text, lines, match_index=0):
    """
    Returns the index of the nth (match_index) occurrence of search_text in lines.
    Raises ValueError if not found.
    """
    matches = [i for i, line in enumerate(lines) if search_text in line]
    if len(matches) > match_index:
        return matches[match_index]
    else:
        raise ValueError(f"'{search_text}' not found {match_index+1} times in lines.")


def get_pk_rows(df):
    """
    Iterates over all rows in the dataframe and returns the formatted lines as a single string.
    """
    lines = []
    for idx, row in df.iterrows():
        values = [
            f"   ",
            f"{1:<1}",
            f"{0:<8}",
            f"{row.values[2]:<0.6f}",
            f"{row.values[3]:>14.6f}",
            f"{row.values[4]:>15.6f}",
            f"{row.values[5]:>14.6f}",
            f"{0.0:>15.8f}",
            f"{0.0:>15.6f}",
        ]
        line = " ".join(values) + "\n"
        lines.append(line)
    return "".join(lines)

def replace_value_in_row(lines, row_idx, old_value, new_value):
    """
    Replace the first occurrence of old_value with new_value in the specified row (row_idx) of the lines list.
    Returns the modified lines.
    """
    if row_idx < 0 or row_idx >= len(lines):
        raise IndexError("Row index out of range.")
    line = lines[row_idx]
    if old_value not in line:
        raise ValueError(f"Value '{old_value}' not found in row {row_idx}.")
    lines[row_idx] = line.replace(old_value, new_value, 1)
    return lines

def get_xsect_rows(df):
    """
    Iterates over all rows in the dataframe and returns the formatted lines as a single string.
    """
    lines = []
    for idx, row in df.iterrows():
        values = [
            f" ",
            f"{0:<8}",
            f"{row.values[0]:<9.3f}",
            f"{row.values[1]:>8.3f}",
            f"{row.values[2]:>12.3f}",
            f"{row.values[3]:>1.0f}",
            f"{row.values[4]:>1.0f}",
        ]
        line = " ".join(values) + "\n"
        lines.append(line)
    return "".join(lines)

def get_xsect_subras_rows(df):
    """
    Iterates over all rows in the dataframe and returns the formatted lines as a single string.
    Format: 0        0.250        0.000    0.000 0
    """
    lines = []
    for idx, row in df.iterrows():
        values = [
            f"{0:<1}",
            f"{row.values[0]:>12.3f}",
            f"{row.values[1]:>12.3f}",
            f"{row.values[2]:>8.3f}",
            f"{int(row.values[3]):<1}",
        ]
        line = " ".join(values) + "\n"
        lines.append(line)
    return "".join(lines)

def extract_coords_from_textfile(content):
    """
    Parses the text file and extracts the start X, Y, and 'A' column for each segment.
    Returns a string formatted as in get_coords_rows.
    The 3rd value in the output line is the count of segments (starting from 1).
    """
    lines = []

    segment_count = 1
    for i, line in enumerate(content):
        # Identify lines that start a segment (e.g., start with 'ALL')
        if line.strip().startswith('ALL'):
            parts = line.split()
            if len(parts) < 12:
                continue  # skip malformed lines
            # Extract X, Y, and A
            x = float(parts[3])
            y = float(parts[4])
            a = float(parts[9])
            # Format as in get_coords_rows (row.values[8]=a, [9]=x, [10]=y)
            values = [
                " ",
                f"{1:<1}",
                f"{0:<6}",
                f"{segment_count:<4}",
                f"{0.000:<8.3f}",
                f"{0.000:<8.3f}",
                f"{a:>13.8f}",
                f"{x:>16.8f}",
                f"{y:>16.8f}",
                f"{0.0:>16.10f}",
                f"{0.0:>16.8f}",
                f"{0.0:>16.8f}",
            ]
            line_str = " ".join(values) + "\n"
            lines.append(line_str)
            segment_count += 1
    return "".join(lines)