#!/bin/bash
set -e

echo "=== Running Pytest ==="
source venv/bin/activate
pytest ../tests/

echo "=== Running Archive Batch Scanner ==="
python3 ../scripts/archive_batch_scanner.py --dir ./chaos_logs

echo "=== Running Batch Upload ==="
FILES=$(find ./chaos_logs -type f -name "*.json")
mkdir -p ./target_has
python3 ../scripts/upload_batch_to_has.py --files $FILES --has-target ./target_has --mcp-url http://localhost:7000/mcp

echo "=== Running Audit Archive ==="
python3 ../scripts/audit_archive.py
