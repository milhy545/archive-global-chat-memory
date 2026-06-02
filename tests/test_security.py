import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.export_single_session import is_path_safe

def test_safe_paths():
    home = Path.home()
    safe_path_1 = home / "some" / "file.json"
    safe_path_2 = Path("/tmp/session_data.json")
    
    assert is_path_safe(safe_path_1) == True
    assert is_path_safe(safe_path_2) == True

def test_unsafe_paths():
    unsafe_path_1 = Path("/etc/passwd")
    unsafe_path_2 = Path("/var/log/syslog")
    
    assert is_path_safe(unsafe_path_1) == False
    assert is_path_safe(unsafe_path_2) == False

def test_path_traversal():
    # If a path has traversal like /tmp/../etc/passwd,
    # the script uses resolve().absolute() before passing to is_path_safe.
    # We should simulate that resolution.
    malicious_input = Path("/tmp/../etc/passwd").resolve().absolute()
    
    # After resolution, it's /etc/passwd, which is unsafe.
    assert is_path_safe(malicious_input) == False
    
    malicious_input2 = Path.home().joinpath("../etc/passwd").resolve().absolute()
    assert is_path_safe(malicious_input2) == False
