import os
import json
from pathlib import Path

def audit_archive_state():
    base_dir = Path(__file__).resolve().parent.parent
    state_dir = base_dir / "state"
    
    archive_state_file = state_dir / "archive_state.json"
    pending_mcp_file = state_dir / "pending_mcp_sync.json"
    
    archived = []
    pending = []
    
    if archive_state_file.exists():
        with open(archive_state_file, "r") as f:
            try:
                archived = json.load(f)
            except json.JSONDecodeError:
                pass
                
    if pending_mcp_file.exists():
        with open(pending_mcp_file, "r") as f:
            try:
                pending = json.load(f)
            except json.JSONDecodeError:
                pass
            
    print("========================================")
    print("        Archive State Audit Report      ")
    print("========================================")
    print(f"Total Fully Archived Items: {len(archived)}")
    print(f"Pending MCP Syncs (Desync): {len(pending)}")
    
    if pending:
        print("\n[!] WARNING: Two-Phase Commit Desync Detected!")
        print("The following items were synced to HAS but NOT to MCP:")
        for item in pending:
            print(f"  - {item}")
        print("\nRun upload_batch_to_has.py again to trigger retry logic.")
    else:
        print("\n[+] Health: OK (No desyncs)")

if __name__ == "__main__":
    audit_archive_state()
