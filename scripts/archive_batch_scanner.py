import os
import json
import argparse
from pathlib import Path

def init_states(base_dir: Path):
    state_dir = base_dir / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    archive_state_file = state_dir / "archive_state.json"
    pending_mcp_file = state_dir / "pending_mcp_sync.json"
    
    archive_state = []
    if not archive_state_file.exists():
        with open(archive_state_file, "w") as f:
            json.dump([], f)
    else:
        try:
            with open(archive_state_file, "r") as f:
                archive_state = json.load(f)
        except json.JSONDecodeError:
            pass
            
    if not pending_mcp_file.exists():
        with open(pending_mcp_file, "w") as f:
            json.dump([], f)
            
    return archive_state

# Safe traversal avoiding symlinks
def scan_directory(target_dir: Path, schemas: dict, archive_state: list):
    found_files = []
    
    for root, dirs, files in os.walk(target_dir, followlinks=False):
        for file in files:
            filepath = Path(root) / file
            if str(filepath.resolve().absolute()) in archive_state:
                continue
            
            # Schema validation
            env_type = detect_environment(filepath, schemas)
            if env_type:
                found_files.append((str(filepath), env_type))
                
    return found_files

def detect_environment(filepath: Path, schemas: dict):
    if filepath.name.endswith(".json") or filepath.name.endswith(".jsonl"):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read(1024)
                if not content.strip(): return None
                
                # Tolerant scan for required keys without full parsing
                for env_name, schema in schemas["environments"].items():
                    if schema["type"] == "json":
                        if all(f'"{k}"' in content for k in schema["required_keys"]):
                            return env_name
        except Exception:
            pass
    return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", required=True, help="Directory to scan securely")
    args = parser.parse_args()
    
    base_dir = Path(__file__).resolve().parent.parent
    schema_path = base_dir / "config" / "env_schemas.json"
    
    with open(schema_path, "r") as f:
        schemas = json.load(f)
        
    target_path = Path(args.dir).resolve().absolute()
    archive_state = init_states(base_dir)
    results = scan_directory(target_path, schemas, archive_state)
    print(json.dumps(results, indent=2))
