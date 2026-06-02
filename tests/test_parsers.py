import os
import sys
import json
import tempfile
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.export_single_session import parse_tolerant_json

def test_parse_valid_json():
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix=".json") as f:
        f.write('{"key": "value", "num": 1}')
        f_path = Path(f.name)
    
    try:
        result = parse_tolerant_json(f_path)
        assert result == {"key": "value", "num": 1}
    finally:
        os.remove(f_path)

def test_parse_missing_bracket_json():
    # Tests the basic tolerance logic (adds '}' if starting with '{' but not ending with it)
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix=".json") as f:
        f.write('{"key": "value"')
        f_path = Path(f.name)
        
    try:
        result = parse_tolerant_json(f_path)
        assert result == {"key": "value"}
    finally:
        os.remove(f_path)

def test_parse_invalid_json():
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix=".json") as f:
        f.write('not a json')
        f_path = Path(f.name)
        
    try:
        result = parse_tolerant_json(f_path)
        assert "error" in result
        assert result["error"] == "Invalid JSON even after tolerant cleanup"
    finally:
        os.remove(f_path)
