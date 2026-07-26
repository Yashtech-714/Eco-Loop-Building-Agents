"""Unit tests for IDFManager."""

from src.idf.manager import IDFManager


def test_idf_manager_initialization(tmp_path):
    """Verify IDFManager initializes and creates backup copies."""
    idf_file = tmp_path / "test_building.idf"
    idf_file.write_text("Building, Test Building;")

    manager = IDFManager(idf_path=idf_file)
    assert manager is not None

    backup = manager.backup_idf()
    assert backup.exists()
    assert backup.read_text() == "Building, Test Building;"
