#!/usr/bin/env python3
"""
data-transformer - Convert between JSON, CSV, YAML formats
"""
import sys
import json
import csv
import io
from pathlib import Path

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

CONFIG_FILE = Path(__file__).parent / "config.json"

def detect_format(data):
    """Detect data format"""
    data = data.strip()
    
    if data.startswith('{') or data.startswith('['):
        return "json"
    elif HAS_YAML and ('---' in data[:100] or ':' in data.split('\n')[0]):
        return "yaml"
    elif ',' in data.split('\n')[0]:
        return "csv"
    else:
        return "text"

def json_to_csv(json_data):
    """Convert JSON to CSV"""
    if isinstance(json_data, list) and len(json_data) > 0 and isinstance(json_data[0], dict):
        # Array of objects
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=json_data[0].keys())
        writer.writeheader()
        writer.writerows(json_data)
        return output.getvalue()
    elif isinstance(json_data, dict):
        # Single object
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["key", "value"])
        for k, v in json_data.items():
            writer.writerow([k, v])
        return output.getvalue()
    else:
        return str(json_data)

def csv_to_json(csv_data):
    """Convert CSV to JSON"""
    input_file = io.StringIO(csv_data)
    reader = csv.DictReader(input_file)
    return list(reader)

def json_to_yaml(json_data):
    """Convert JSON to YAML"""
    if not HAS_YAML:
        return None, "pip install pyyaml"
    return yaml.dump(json_data, default_flow_style=False)

def yaml_to_json(yaml_data):
    """Convert YAML to JSON"""
    if not HAS_YAML:
        return None, "pip install pyyaml"
    return yaml.safe_load(yaml_data)

def transform_file(input_file, output_file=None, target_format=None):
    """Transform file from one format to another"""
    path = Path(input_file)
    if not path.exists():
        return None, f"File not found: {input_file}"
    
    # Read input
    data = path.read_text()
    source_format = detect_format(data)
    
    # Parse input
    if source_format == "json":
        parsed = json.loads(data)
    elif source_format == "yaml" and HAS_YAML:
        parsed = yaml.safe_load(data)
    elif source_format == "csv":
        parsed = csv_to_json(data)
    else:
        return None, f"Unknown format: {source_format}"
    
    # Determine target format
    if not target_format and output_file:
        ext = Path(output_file).suffix.lower()
        if ext == '.json':
            target_format = "json"
        elif ext in ['.yaml', '.yml']:
            target_format = "yaml"
        elif ext == '.csv':
            target_format = "csv"
    
    if not target_format:
        target_format = "json"
    
    # Convert
    if target_format == "json":
        result = json.dumps(parsed, indent=2)
    elif target_format == "yaml":
        result = json_to_yaml(parsed)
        if isinstance(result, tuple):  # Error
            return result
    elif target_format == "csv":
        result = json_to_csv(parsed)
    else:
        return None, f"Unknown target format: {target_format}"
    
    # Write output
    if output_file:
        Path(output_file).write_text(result)
        return output_file, f"Converted {source_format} → {target_format}"
    else:
        return result, f"Converted {source_format} → {target_format}"

def pretty_print(input_file):
    """Pretty print JSON/YAML"""
    path = Path(input_file)
    if not path.exists():
        return None, f"File not found: {input_file}"
    
    data = path.read_text()
    fmt = detect_format(data)
    
    if fmt == "json":
        parsed = json.loads(data)
        return json.dumps(parsed, indent=2), "pretty-printed"
    elif fmt == "yaml" and HAS_YAML:
        parsed = yaml.safe_load(data)
        return yaml.dump(parsed, default_flow_style=False), "pretty-printed"
    else:
        return data, "unchanged"

def main():
    if len(sys.argv) < 2:
        print("🔄 Data Transformer")
        print("")
        print("Usage:")
        print(f"  {sys.argv[0]} convert <input> [output] [format]")
        print(f"  {sys.argv[0]} pretty <input>")
        print(f"  {sys.argv[0]} detect <input>")
        print("")
        print("Formats: json, csv, yaml")
        print("")
        print("Examples:")
        print(f'  {sys.argv[0]} convert data.json data.csv')
        print(f'  {sys.argv[0]} convert data.yaml data.json')
        print(f'  {sys.argv[0]} pretty config.json')
        sys.exit(0)
    
    command = sys.argv[1]
    
    if command == "convert":
        if len(sys.argv) < 3:
            print("❌ Missing input file")
            sys.exit(1)
        input_file = sys.argv[2]
        output_file = sys.argv[3] if len(sys.argv) > 3 else None
        fmt = sys.argv[4] if len(sys.argv) > 4 else None
        
        result, msg = transform_file(input_file, output_file, fmt)
        if result:
            if output_file:
                print(f"✅ {msg}: {result}")
            else:
                print(result)
        else:
            print(f"❌ {msg}")
            sys.exit(1)
    
    elif command == "pretty":
        if len(sys.argv) < 3:
            print("❌ Missing input file")
            sys.exit(1)
        input_file = sys.argv[2]
        result, msg = pretty_print(input_file)
        if result:
            print(result)
        else:
            print(f"❌ {msg}")
            sys.exit(1)
    
    elif command == "detect":
        if len(sys.argv) < 3:
            print("❌ Missing input file")
            sys.exit(1)
        input_file = sys.argv[2]
        path = Path(input_file)
        if not path.exists():
            print(f"❌ File not found: {input_file}")
            sys.exit(1)
        
        data = path.read_text()
        fmt = detect_format(data)
        print(f"📄 {input_file}: {fmt.upper()} format")
    
    else:
        print(f"❌ Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
