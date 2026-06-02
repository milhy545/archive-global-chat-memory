import os
import json
import shutil
import argparse
import tempfile
from pathlib import Path

ALLOWED_DIRS = [
    Path.home(),
    Path("/tmp")
]

def is_path_safe(p: Path) -> bool:
    for d in ALLOWED_DIRS:
        if p.is_relative_to(d):
            return True
    return False

def parse_tolerant_json(filepath: Path):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
        tmp_path = Path(tmp.name)
        
    try:
        shutil.copy2(filepath, tmp_path)
        
        with open(tmp_path, "r", encoding="utf-8") as f:
            data = f.read().strip()
            
            # Very basic tolerance for active logs
            if data.startswith("{") and not data.endswith("}"):
                data += "}"
            if data.startswith("[") and not data.endswith("]"):
                data += "]"
                
            try:
                return json.loads(data)
            except json.JSONDecodeError as e:
                return {"error": "Invalid JSON even after tolerant cleanup", "details": str(e)}
    finally:
        os.remove(tmp_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="Session file to export")
    args = parser.parse_args()
    
    target_file = Path(args.file).resolve().absolute()
    
    if not is_path_safe(target_file):
        print(json.dumps({"error": "Path traversal detected or path not in allowed directories."}))
        exit(1)
        
    if not target_file.exists():
        print(json.dumps({"error": "File does not exist."}))
        exit(1)
        
    result = parse_tolerant_json(target_file)
    print(json.dumps(result, indent=2))
