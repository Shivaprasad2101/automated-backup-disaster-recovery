import pytest
from backup.verify import verify_backup


def test_missing_backup_file():
    with pytest.raises(SystemExit):
        verify_backup("backups/does_not_exist.archive.gz")


def test_empty_backup_file(tmp_path):
    empty_file = tmp_path / "empty.archive.gz"
    empty_file.write_bytes(b"")

    with pytest.raises(SystemExit):
        verify_backup(str(empty_file))