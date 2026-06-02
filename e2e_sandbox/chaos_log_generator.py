import os
import json
import time
import argparse
from pathlib import Path
import threading

def create_clean_log(target_dir: Path):
    env_dir = target_dir / "clean_env"
    env_dir.mkdir(parents=True, exist_ok=True)
    with open(env_dir / "log_1.json", "w", encoding="utf-8") as f:
        json.dump({"role": "user", "content": "Clean log entry", "timestamp": "2026-06-02T00:00:00Z"}, f)

def create_corrupted_log(target_dir: Path):
    env_dir = target_dir / "corrupted_env"
    env_dir.mkdir(parents=True, exist_ok=True)
    with open(env_dir / "log_corrupted.json", "w", encoding="utf-8") as f:
        f.write('{"role": "user", "content": "Corrupted log entry", "timestamp": "2026-06-02T00:00:00Z"') # Missing closing brace

def create_path_traversal_trap(target_dir: Path):
    env_dir = target_dir / "traversal_env"
    env_dir.mkdir(parents=True, exist_ok=True)
    trap_dir = target_dir / ".." / "trap_dir"
    try:
        trap_dir.mkdir(parents=True, exist_ok=True)
        with open(trap_dir / "trap.txt", "w", encoding="utf-8") as f:
            f.write("You fell into a path traversal trap!")
    except Exception as e:
        print(f"Path traversal setup failed (expected if permissions restrict it): {e}")

def hold_file_open(filepath: Path):
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write('{"role": "system", "content": "Locked file entry"}')
            time.sleep(10) # Simulate an active editor holding the file
    except Exception as e:
        print(f"Error in lock thread: {e}")

def create_locked_log(target_dir: Path):
    env_dir = target_dir / "locked_env"
    env_dir.mkdir(parents=True, exist_ok=True)
    filepath = env_dir / "locked_log.json"
    t = threading.Thread(target=hold_file_open, args=(filepath,), daemon=True)
    t.start()
    print(f"Started background thread to lock {filepath} for 10 seconds.")

def generate_chaos(target_path: str):
    target_dir = Path(target_path).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    
    create_clean_log(target_dir)
    create_corrupted_log(target_dir)
    create_path_traversal_trap(target_dir)
    create_locked_log(target_dir)
    
    print(f"Chaos logs generated successfully in {target_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chaos log generator for E2E Archive Sandbox")
    parser.add_argument("--target", required=True, help="Target directory to generate chaos logs")
    args = parser.parse_args()
    
    generate_chaos(args.target)
