import xml.etree.ElementTree as ET
import pandas as pd

# Path to your XML file
xml_path = r'XML\PP_CORONACION_T9A_TRONCO.xml'
tree = ET.parse(xml_path)
root = tree.getroot()
# Namespace handling
ns = {'lx': 'http://www.landxml.org/schema/LandXML-1.2'}

def get_cej_dataframe():
    alignments = []
    for alignment in root.findall('.//lx:Alignment', ns):
        name = alignment.get('name')
        length = alignment.get('length')
        staStart = alignment.get('staStart')
        # Segments: list of dicts with type, dir, length, start, end
        segments = []
        for line in alignment.findall('.//lx:Line', ns):
            seg = {
                'type': 'Line',
                'dir': line.get('dir'),
                'length': line.get('length'),
                'start': line.find('lx:Start', ns).text if line.find('lx:Start', ns) is not None else None,
                'end': line.find('lx:End', ns).text if line.find('lx:End', ns) is not None else None
            }
            segments.append(seg)

        # Build istram_text
        istram_lines = []
        for seg in segments:
            # Use start and end if available, otherwise default to 0.0
            start_x, start_y = ("0.000000000", "0.000000000")
            end_x, end_y = ("0.000000000", "0.000000000")
            if seg['start']:
                try:
                    start_x, start_y = [f"{float(coord):.6f}" for coord in seg['start'].split()]
                except Exception:
                    pass
            if seg['end']:
                try:
                    end_x, end_y = [f"{float(coord):.6f}" for coord in seg['end'].split()]
                except Exception:
                    pass
            istram_lines.append(
                f" ALL FIJA-2P+R       8  {start_y} {start_x}    0.000000   0.000000   0.000000   0.000000  {float(seg['length']):.6f}  0.000000      0.000000      0 0.000000 0 0 0.000000")
            istram_lines.append(f"                        {end_y} {end_x}")
        istram_text = "\n".join(istram_lines) + "\n"

        alignments.append({
            'name': name,
            'length': float(length) if length else None,
            'staStart': float(staStart) if staStart else None,
            'segments': segments,
            'istram_text': istram_text
        })

    # Create DataFrame
    df = pd.DataFrame(alignments)
    return df

