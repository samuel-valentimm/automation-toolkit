import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import metadata


def test_load_metadata_success(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    data = {
        "backup_name": "backup_20261129.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-11-29T20:00:00",
        "file_count": 5,
        "size_bytes": 2048
    }

    metadata_path = metadata_dir / "backup_20261129.json"
    metadata_path.write_text(json.dumps(data), encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_metadata("backup_20261129.zip")

    assert result == data


def test_load_metadata_not_found(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_metadata("backup_inexistente.zip")

    assert result is None


def test_load_metadata_corrupted(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    metadata_path = metadata_dir / "backup_20261129.json"
    metadata_path.write_text("{json invalido", encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_metadata("backup_20261129.zip")

    assert result is None


def test_load_metadata_invalid(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    data = {
        "backup_name": "backup_20261129.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-11-29T20:00:00",
        "file_count": -5,
        "size_bytes": 2048
    }

    metadata_path = metadata_dir / "backup_20261129.json"
    metadata_path.write_text(json.dumps(data), encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_metadata("backup_20261129.zip")

    assert result is None


def test_validate_metadata_missing_field():
    data = {
        "backup_name": "backup_20261129.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-11-29T20:00:00",
        "file_count": 5
    }

    assert metadata.validate_metadata(data) is False


def test_validate_metadata_invalid_file_count():
    data = {
        "backup_name": "backup_20261129.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-11-29T20:00:00",
        "file_count": "cinco",
        "size_bytes": 2048
    }

    assert metadata.validate_metadata(data) is False


def test_validate_metadata_invalid_date():
    data = {
        "backup_name": "backup_20261129.zip",
        "source": "C:/Users/Teste",
        "created_at": "data invalida",
        "file_count": 5,
        "size_bytes": 2048
    }

    assert metadata.validate_metadata(data) is False


def test_validate_metadata_not_dict():
    assert metadata.validate_metadata([]) is False


def test_load_metadata_mismatched_backup_name(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    data = {
        "backup_name": "backup_diferente.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-11-29T20:00:00",
        "file_count": 5,
        "size_bytes": 2048
    }

    metadata_path = metadata_dir / "backup_20261129.json"
    metadata_path.write_text(json.dumps(data), encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_metadata("backup_20261129.zip")

    assert result is None


def test_load_all_metadata_empty(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_all_metadata()

    assert result == []


def test_load_all_metadata_single(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    data = {
        "backup_name": "backup_20261204.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-12-04T10:00:00",
        "file_count": 5,
        "size_bytes": 2048
    }

    metadata_path = metadata_dir / "backup_20261204.json"
    metadata_path.write_text(json.dumps(data), encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_all_metadata()

    assert result == [data]


def test_load_all_metadata_multiple(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    data_1 = {
        "backup_name": "backup_20261204_100000.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-12-04T10:00:00",
        "file_count": 5,
        "size_bytes": 2048
    }

    data_2 = {
        "backup_name": "backup_20261204_110000.zip",
        "source": "C:/Users/Documentos",
        "created_at": "2026-12-04T11:00:00",
        "file_count": 8,
        "size_bytes": 4096
    }

    metadata_1 = metadata_dir / "backup_20261204_100000.json"
    metadata_2 = metadata_dir / "backup_20261204_110000.json"

    metadata_1.write_text(json.dumps(data_1), encoding="utf-8")
    metadata_2.write_text(json.dumps(data_2), encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_all_metadata()

    assert len(result) == 2
    assert data_1 in result
    assert data_2 in result


def test_load_all_metadata_ignores_invalid(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    valid_data = {
        "backup_name": "backup_valido.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-12-04T10:00:00",
        "file_count": 5,
        "size_bytes": 2048
    }

    invalid_data = {
        "backup_name": "backup_invalido.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-12-04T11:00:00",
        "file_count": -5,
        "size_bytes": 2048
    }

    valid_path = metadata_dir / "backup_valido.json"
    invalid_path = metadata_dir / "backup_invalido.json"

    valid_path.write_text(json.dumps(valid_data), encoding="utf-8")
    invalid_path.write_text(json.dumps(invalid_data), encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_all_metadata()

    assert result == [valid_data]


def test_load_all_metadata_ignores_corrupted(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    valid_data = {
        "backup_name": "backup_valido.zip",
        "source": "C:/Users/Teste",
        "created_at": "2026-12-04T10:00:00",
        "file_count": 5,
        "size_bytes": 2048
    }

    valid_path = metadata_dir / "backup_valido.json"
    corrupted_path = metadata_dir / "backup_corrompido.json"

    valid_path.write_text(json.dumps(valid_data), encoding="utf-8")
    corrupted_path.write_text("{json invalido", encoding="utf-8")

    monkeypatch.setattr(metadata, "metadata_dir", metadata_dir)

    result = metadata.load_all_metadata()

    assert result == [valid_data]