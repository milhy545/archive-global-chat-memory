import os
import json
import argparse
import subprocess
import urllib.request
import fcntl
from pathlib import Path

def acquire_lock(lock_file: Path):
    f = open(lock_file, "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except BlockingIOError:
        print("Could not acquire lock, another instance is running.")
        exit(1)

def release_lock(f):
    fcntl.flock(f, fcntl.LOCK_UN)
    f.close()

def load_state(state_file: Path):
    if not state_file.exists():
        with open(state_file, "w") as f:
            json.dump([], f)
        return []
    with open(state_file, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_state(state_file: Path, state: list):
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2)

def upload_to_has(file_path: str, target: str):
    # Secure subprocess.run without shell=True
    result = subprocess.run(["rsync", "-avz", file_path, target], capture_output=True, text=True)
    return result.returncode == 0

def call_mcp_store(file_path: str, mcp_url: str):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            file_content = f.read()
    except Exception as e:
        print(f"Failed to read file {file_path} for MCP sync: {e}")
        return False

    data = json.dumps({
        "jsonrpc": "2.0",
        "method": "store_memory",
        "params": {"id": file_path, "content": file_content},
        "id": 1
    }).encode("utf-8")
    req = urllib.request.Request(mcp_url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode())
            return not res.get("error")
    except Exception as e:
        print(f"MCP sync failed: {e}")
        return False

def check_mcp_duplicate(file_path: str, mcp_url: str):
    data = json.dumps({
        "jsonrpc": "2.0",
        "method": "search_memories",
        "params": {"query": file_path},
        "id": 2
    }).encode("utf-8")
    req = urllib.request.Request(mcp_url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode())
            result = res.get("result")
            if not result:
                return False
            memories = result.get("memories", []) if isinstance(result, dict) else (result if isinstance(result, list) else [])
            return len(memories) > 0
    except Exception as e:
        print(f"MCP deduplication check failed: {e}")
        return False

def main(args_list=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--files", nargs="+", required=True, help="List of absolute paths to upload")
    parser.add_argument("--has-target", required=True, help="Rsync target destination")
    parser.add_argument("--mcp-url", required=True, help="Mega-Orchestrator MCP URL")
    args = parser.parse_args(args_list)
    
    base_dir = Path(__file__).resolve().parent.parent
    state_dir = base_dir / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    
    lock_file = state_dir / "archive_state.lock"
    archive_state_file = state_dir / "archive_state.json"
    pending_mcp_file = state_dir / "pending_mcp_sync.json"
    
    lock = acquire_lock(lock_file)
    try:
        archive_state = load_state(archive_state_file)
        pending_mcp = load_state(pending_mcp_file)
        
        # Phase 1: Retry pending MCP syncs (2PC recovery)
        new_pending = []
        for pending_item in pending_mcp:
            print(f"Retrying pending MCP sync for {pending_item}...")
            if call_mcp_store(pending_item, args.mcp_url):
                archive_state.append(pending_item)
            else:
                new_pending.append(pending_item)
        pending_mcp = new_pending
        save_state(pending_mcp_file, pending_mcp)
        save_state(archive_state_file, archive_state)
        
        # Phase 2: Process new files using Two-Phase Commit
        for f in args.files:
            file_abs = str(Path(f).resolve().absolute())
            if file_abs in archive_state:
                continue
                
            # Deduplication check via MCP search_memories
            if check_mcp_duplicate(file_abs, args.mcp_url):
                print(f"Skipping {file_abs}, already exists in MCP database.")
                archive_state.append(file_abs)
                save_state(archive_state_file, archive_state)
                continue
                
            # Log intention
            pending_mcp.append(file_abs)
            save_state(pending_mcp_file, pending_mcp)
            
            print(f"Uploading {file_abs} to HAS...")
            if upload_to_has(file_abs, args.has_target):
                print(f"Syncing {file_abs} to MCP...")
                if call_mcp_store(file_abs, args.mcp_url):
                    pending_mcp.remove(file_abs)
                    archive_state.append(file_abs)
                    save_state(pending_mcp_file, pending_mcp)
                    save_state(archive_state_file, archive_state)
                    print(f"Successfully archived {file_abs} (2PC complete)")
                else:
                    print(f"Uploaded to HAS but MCP sync failed for {file_abs} (Desync)")
            else:
                pending_mcp.remove(file_abs)
                save_state(pending_mcp_file, pending_mcp)
                print(f"Failed to upload {file_abs} to HAS")
                
    finally:
        release_lock(lock)


if __name__ == "__main__":
    main()
