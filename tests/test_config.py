import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from config import (
    validate_config,
    save_config,
    load_config,
    get_invalid_config_fields,
    backup_config
    )
import config


def setup_config_paths(tmp_path, monkeypatch):
    test_file = tmp_path / "config.json"
    backup_dir = tmp_path / "config_backups"
    backup_dir.mkdir()

    monkeypatch.setattr(config, "config_file", test_file)
    monkeypatch.setattr(config, "config_backup_dir", backup_dir)

    return test_file, backup_dir


@pytest.mark.parametrize(
    "settings, expected",
    [
        (
            {"retention_days": 30, "cleanup_on_startup": False},
            True
        ),
        (
            {"retention_days": 90, "cleanup_on_startup": False},
            False
        ),
        (
            {"retention_days": 30, "cleanup_on_startup": "False"},
            False
        ),
        (
            ["30", False],
            False
        )
    ]
)
def test_validate_config(settings, expected):
    assert validate_config(settings) is expected


def test_load_config(tmp_path, monkeypatch):
    test_file = tmp_path / "config.json"
    monkeypatch.setattr(config, "config_file", test_file)

    settings = {
        "retention_days": 15,
        "cleanup_on_startup": True
    }

    save_config(settings)
    loaded_config = load_config()

    assert loaded_config == settings


def test_load_corrupted_config(tmp_path, monkeypatch):
    test_file = tmp_path / "config.json"
    monkeypatch.setattr(config, "config_file", test_file)

    test_file.write_text("{ configuração inválida }", encoding="utf-8")

    with pytest.raises(ValueError, match="corrompido"):
        load_config()

    assert test_file.read_text(encoding="utf-8") == "{ configuração inválida }"


def test_load_missing_config(tmp_path, monkeypatch):
    test_file = tmp_path / "config.json"
    monkeypatch.setattr(config, "config_file", test_file)

    loaded_config = load_config()

    assert loaded_config is None
    assert not test_file.exists()


def test_get_invalid_config_fields():
    settings = {
        "retention_days": 90,
        "cleanup_on_startup": "False"
    }

    invalid_fields = get_invalid_config_fields(settings)

    assert invalid_fields == [
        "retention_days",
        "cleanup_on_startup"
    ]


def test_backup_config(tmp_path, monkeypatch):
    test_file, backup_dir = setup_config_paths(tmp_path, monkeypatch)

    original_content = '{"retention_days": 30, "cleanup_on_startup": false}'
    test_file.write_text(original_content, encoding = "utf-8")

    backup_file = backup_config()

    assert backup_file.exists()
    assert backup_file.parent == backup_dir
    assert backup_file.read_text(encoding = "utf-8") == original_content


def test_backup_config_without_existing_file(tmp_path, monkeypatch):
    test_file, backup_dir = setup_config_paths(tmp_path, monkeypatch)

    backup_file = backup_config()

    assert backup_file is None
    assert list(backup_dir.iterdir()) == []


def test_repair_config_preserves_valid_and_unknown_fields(tmp_path, monkeypatch):
    test_file, backup_dir = setup_config_paths(tmp_path, monkeypatch)

    settings = {
        "retention_days": 90,
        "cleanup_on_startup": True,
        "custom_setting": "preservar"
    }

    save_original = settings.copy()

    test_file.write_text(
        '{"retention_days": 90, "cleanup_on_startup": true, "custom_setting": "preservar"}',
        encoding="utf-8"
    )

    repaired_config = config.repair_config(settings)

    assert settings == save_original

    assert repaired_config["retention_days"] == 30
    assert repaired_config["cleanup_on_startup"] is True
    assert repaired_config["custom_setting"] == "preservar"

    assert test_file.exists()
    assert len(list(backup_dir.iterdir())) == 1
    assert save_original["retention_days"] == 90


def test_reset_config(tmp_path, monkeypatch):
    test_file, backup_dir = setup_config_paths(tmp_path, monkeypatch)

    original_content = '{"retention_days": 90, "cleanup_on_startup": true}'
    test_file.write_text(original_content, encoding="utf-8")

    restored_config = config.reset_config()

    assert restored_config == config.DEFAULT_CONFIG
    assert config.load_config() == config.DEFAULT_CONFIG

    backup_files = list(backup_dir.iterdir())

    assert len(backup_files) == 1
    assert backup_files[0].read_text(encoding="utf-8") == original_content


def test_repair_config_with_invalid_structure():
    settings = ["30", False]

    with pytest.raises(ValueError, match = "estrutura invalida"):
        config.repair_config(settings)