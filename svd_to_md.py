import xml.etree.ElementTree as ET
import argparse
import sys
import os

def parse_svd(svd_file):
    try:
        tree = ET.parse(svd_file)
        root = tree.getroot()
        return root
    except Exception as e:
        print(f"Error parsing SVD file: {e}", file=sys.stderr)
        sys.exit(1)

def generate_markdown(root, output_file):
    with open(output_file, 'w', encoding='utf-8') as f:
        device_name = root.find('name').text if root.find('name') is not None else "Unknown Device"
        device_desc = root.find('description').text if root.find('description') is not None else ""
        
        f.write(f"# {device_name}\n\n")
        f.write(f"{device_desc}\n\n")
        
        peripherals = root.findall('.//peripherals/peripheral')
        if not peripherals:
            print("No peripherals found in SVD file.", file=sys.stderr)
            return

        # Map peripherals by name for derivedFrom resolution
        periph_map = {p.find('name').text: p for p in peripherals if p.find('name') is not None}

        # Sort peripherals by base address
        peripherals.sort(key=lambda p: int(p.find('baseAddress').text, 0) if p.find('baseAddress') is not None else 0)

        for periph in peripherals:
            p_name = periph.find('name').text
            p_base_elem = periph.find('baseAddress')
            p_base = p_base_elem.text if p_base_elem is not None else "N/A"
            p_desc_elem = periph.find('description')
            p_desc = " ".join(p_desc_elem.text.split()) if p_desc_elem is not None and p_desc_elem.text else ""
            
            f.write(f"## {p_name}\n\n")
            f.write(f"**Base Address:** `{p_base}`\n\n")
            f.write(f"{p_desc}\n\n")
            
            registers = periph.findall('.//registers/register')
            
            # Handle derivedFrom if no registers found directly
            if not registers and 'derivedFrom' in periph.attrib:
                derived_from = periph.attrib['derivedFrom']
                if derived_from in periph_map:
                    parent_periph = periph_map[derived_from]
                    registers = parent_periph.findall('.//registers/register')
            
            if not registers:
                f.write("_No registers defined._\n\n")
                continue
                
            f.write("| Register | Offset | Access | Reset Value | Description |\n")
            f.write("| :--- | :--- | :--- | :--- | :--- |\n")
            
            # Sort registers by address offset
            registers.sort(key=lambda r: int(r.find('addressOffset').text, 0) if r.find('addressOffset') is not None else 0)

            for reg in registers:
                r_name = reg.find('name').text
                r_offset_elem = reg.find('addressOffset')
                r_offset = r_offset_elem.text if r_offset_elem is not None else "N/A"
                
                r_access_elem = reg.find('access')
                r_access = r_access_elem.text if r_access_elem is not None else ""
                
                r_reset_elem = reg.find('resetValue')
                r_reset = r_reset_elem.text if r_reset_elem is not None else ""
                
                r_desc_elem = reg.find('description')
                r_desc = " ".join(r_desc_elem.text.split()) if r_desc_elem is not None and r_desc_elem.text else ""
                
                # Escape pipe characters in description to avoid breaking table
                r_desc = r_desc.replace('|', '\\|')
                
                f.write(f"| **{r_name}** | `{r_offset}` | {r_access} | {r_reset} | {r_desc} |\n")
            
            f.write("\n")
            
    print(f"Markdown generated: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Convert SVD file to Markdown table.")
    parser.add_argument("input_svd", help="Path to input .svd file")
    parser.add_argument("-o", "--output", help="Path to output .md file", default=None)
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input_svd):
        print(f"Error: File '{args.input_svd}' not found.", file=sys.stderr)
        sys.exit(1)
        
    if args.output is None:
        args.output = os.path.splitext(args.input_svd)[0] + ".md"
        
    root = parse_svd(args.input_svd)
    generate_markdown(root, args.output)

if __name__ == "__main__":
    main()
