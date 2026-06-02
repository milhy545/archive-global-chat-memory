import sys
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import scripts.upload_batch_to_has as upload_batch_to_has

def test_twopc_successful_upload():
    # Phase 2 complete success
    with mock.patch("scripts.upload_batch_to_has.upload_to_has", return_value=True) as mock_upload, \
         mock.patch("scripts.upload_batch_to_has.call_mcp_store", return_value=True) as mock_mcp, \
         mock.patch("scripts.upload_batch_to_has.load_state", return_value=[]) as mock_load, \
         mock.patch("scripts.upload_batch_to_has.save_state") as mock_save, \
         mock.patch("scripts.upload_batch_to_has.acquire_lock", return_value=mock.MagicMock()), \
         mock.patch("scripts.upload_batch_to_has.release_lock"):
         
        upload_batch_to_has.main(["--files", "/tmp/file1.json", "--has-target", "target", "--mcp-url", "http://mcp"])
        
        file_abs = str(Path("/tmp/file1.json").resolve().absolute())
        mock_upload.assert_called_once_with(file_abs, "target")
        mock_mcp.assert_called_once_with(file_abs, "http://mcp")
        assert mock_save.call_count >= 4

def test_twopc_desync_failure():
    with mock.patch("scripts.upload_batch_to_has.upload_to_has", return_value=True), \
         mock.patch("scripts.upload_batch_to_has.call_mcp_store", return_value=False), \
         mock.patch("scripts.upload_batch_to_has.load_state", return_value=[]), \
         mock.patch("scripts.upload_batch_to_has.save_state") as mock_save, \
         mock.patch("scripts.upload_batch_to_has.acquire_lock", return_value=mock.MagicMock()), \
         mock.patch("scripts.upload_batch_to_has.release_lock"):
         
        upload_batch_to_has.main(["--files", "/tmp/file2.json", "--has-target", "target", "--mcp-url", "http://mcp"])
        
        file_abs = str(Path("/tmp/file2.json").resolve().absolute())
        
        pending_states = [call.args[1] for call in mock_save.call_args_list if "pending_mcp" in str(call.args[0])]
        assert len(pending_states) > 0
        assert file_abs in pending_states[-1]

def test_twopc_recovery():
    file_abs = str(Path("/tmp/file3.json").resolve().absolute())
    
    def side_effect_load_state(path):
        if "pending_mcp_sync" in str(path):
            return [file_abs]
        return []

    with mock.patch("scripts.upload_batch_to_has.upload_to_has", return_value=True), \
         mock.patch("scripts.upload_batch_to_has.call_mcp_store", return_value=True) as mock_mcp, \
         mock.patch("scripts.upload_batch_to_has.load_state", side_effect=side_effect_load_state), \
         mock.patch("scripts.upload_batch_to_has.save_state") as mock_save, \
         mock.patch("scripts.upload_batch_to_has.acquire_lock", return_value=mock.MagicMock()), \
         mock.patch("scripts.upload_batch_to_has.release_lock"):
         
        upload_batch_to_has.main(["--files", "/tmp/file4.json", "--has-target", "target", "--mcp-url", "http://mcp"])
        
        mock_mcp.assert_any_call(file_abs, "http://mcp")
        pending_states = [call.args[1] for call in mock_save.call_args_list if "pending_mcp" in str(call.args[0])]
        assert file_abs not in pending_states[-1]
