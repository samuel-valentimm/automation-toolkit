import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cleanup import (
    get_backup_age, 
    handle_empty_or_single_backup, 
    classify_backups,
    delete_old_backups,
    check_old_backups
)


def create_backup_with_age(directory, filename, days):
    backup = directory / filename
    backup.touch()

    timestamp = datetime.now().timestamp() - (days * 86400)
    os.utime(backup, (timestamp, timestamp))

    return backup


def test_get_backup_age(tmp_path):
    backup = tmp_path / "backup_teste.zip"
    backup.touch()

    age = get_backup_age(backup)

    assert isinstance(age, timedelta)


def test_get_backup_age_future_date(tmp_path):
    backup = tmp_path / "backup_futuro.zip"
    backup.touch()

    future_time = datetime.now().timestamp() + 86400
    os.utime(backup, (future_time, future_time))

    age = get_backup_age(backup)

    assert age is None


def test_handle_empty_backups():
    result = handle_empty_or_single_backup([], 30)

    assert result is True


def test_handle_single_recent_backup(tmp_path):
    backup = tmp_path / "backup_recente.zip"
    backup.touch()

    result = handle_empty_or_single_backup([backup], 30)

    assert result is True
    assert backup.exists()


def test_handle_single_old_backup(tmp_path):
    backup = create_backup_with_age(
        tmp_path, "backup_antigo.zip", 40
    )

    result = handle_empty_or_single_backup([backup], 30)

    assert result is True
    assert backup.exists()


def test_classify_two_old_backups(tmp_path):
    older_backup = create_backup_with_age(
    tmp_path, "backup_40_dias.zip", 40
    )

    newer_backup = create_backup_with_age(
    tmp_path, "backup_35_dias.zip", 35
    )

    old_backups = classify_backups([older_backup, newer_backup], 30)

    assert older_backup in old_backups
    assert newer_backup not in old_backups


def test_classify_two_recent_backups(tmp_path):
    backup_5_days = create_backup_with_age(
    tmp_path, "backup_5_dias.zip", 5
    )

    backup_10_days = create_backup_with_age(
        tmp_path, "backup_10_dias.zip", 10
    )

    old_backups = classify_backups([backup_5_days, backup_10_days], 30)

    assert old_backups == []


def test_classify_old_and_recent_backups(tmp_path):
    old_backup = create_backup_with_age(
    tmp_path, "backup_antigo.zip", 40
    )

    recent_backup = create_backup_with_age(
        tmp_path, "backup_recente.zip", 5
    )

    old_backups = classify_backups([old_backup, recent_backup], 30)

    assert old_backup in old_backups
    assert recent_backup not in old_backups


def test_classify_future_and_old_backups(tmp_path):
    future_backup = tmp_path / "backup_futuro.zip"

    old_backup = create_backup_with_age(
    tmp_path, "backup_antigo.zip", 40
    )

    future_backup.touch()

    future_time = datetime.now().timestamp() + 86400

    os.utime(future_backup, (future_time, future_time))

    old_backups = classify_backups([future_backup, old_backup], 30)

    assert old_backup in old_backups
    assert future_backup not in old_backups


def test_delete_old_backups(tmp_path):
    backup = tmp_path / "backup_antigo.zip"
    backup.touch()

    delete_old_backups([backup])

    assert not backup.exists()


def test_delete_old_backup_and_metadata(tmp_path, monkeypatch):
    backup_dir = tmp_path / "backups"
    metadata_dir = tmp_path / "metadata"

    backup_dir.mkdir()
    metadata_dir.mkdir()

    backup = backup_dir / "backup_teste.zip"
    metadata = metadata_dir / "backup_teste.json"

    backup.touch()
    metadata.touch()

    monkeypatch.setattr("cleanup.metadata_dir", metadata_dir)

    removed, failed = delete_old_backups([backup])

    assert removed == 1
    assert failed == 0
    assert not backup.exists()
    assert not metadata.exists()


def test_delete_backup_without_metadata(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    backup = tmp_path / "backup_teste.zip"
    backup.touch()

    monkeypatch.setattr("cleanup.metadata_dir", metadata_dir)

    removed, failed = delete_old_backups([backup])

    assert removed == 1
    assert failed == 0
    assert not backup.exists()


def test_delete_backup_metadata_failure(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    backup = tmp_path / "backup_teste.zip"
    metadata = metadata_dir / "backup_teste.json"

    backup.touch()
    metadata.touch()

    monkeypatch.setattr("cleanup.metadata_dir", metadata_dir)

    def fail_metadata_deletion():
        raise PermissionError("Acesso negado")

    monkeypatch.setattr(
        metadata.__class__,
        "unlink",
        lambda self, *args, **kwargs: (
            fail_metadata_deletion()
            if self == metadata
            else Path.unlink(self, *args, **kwargs)
        )
    )

    removed, failed = delete_old_backups([backup])

    assert removed == 1
    assert failed == 0
    assert not backup.exists()
    assert metadata.exists()


def test_delete_backup_failure_preserves_metadata(tmp_path, monkeypatch):
    metadata_dir = tmp_path / "metadata"
    metadata_dir.mkdir()

    backup = tmp_path / "backup_teste.zip"
    metadata = metadata_dir / "backup_teste.json"

    backup.touch()
    metadata.touch()

    monkeypatch.setattr("cleanup.metadata_dir", metadata_dir)

    def fail_backup_deletion():
        raise PermissionError("Acesso negado")

    monkeypatch.setattr(
        backup.__class__,
        "unlink",
        lambda self, *args, **kwargs: (
            fail_backup_deletion()
            if self == backup
            else Path.unlink(self, *args, **kwargs)
        )
    )

    removed, failed = delete_old_backups([backup])

    assert removed == 0
    assert failed == 1
    assert backup.exists()
    assert metadata.exists()


def test_delete_missing_backup(tmp_path):
    backup = tmp_path / "backup_inexistente.zip"

    delete_old_backups([backup])

    assert not backup.exists()


def test_delete_empty_list():
    delete_old_backups([])


def test_cleanup_all_old_backups(tmp_path):
    days_list = [90, 80, 70, 60, 50, 40, 35, 32]

    backups = [
        create_backup_with_age(
            tmp_path, f"backup_{days}_dias.zip", days
    )
    for days in days_list
    ]

    old_backups = classify_backups(backups, 30)
    delete_old_backups(old_backups)

    for backup, days in zip(backups, days_list):
        if days == 32:
            assert backup.exists()
        else:
            assert not backup.exists()


def test_check_old_backups_empty(monkeypatch):
    monkeypatch.setattr("cleanup.get_backups", lambda: [])

    monkeypatch.setattr(
        "cleanup.load_config",
        lambda: {"retention_days": 30, "cleanup_on_startup": False}
)

    result = check_old_backups()

    assert result is None


def test_check_old_backups_single_backup(monkeypatch, tmp_path):

    monkeypatch.setattr(
        "cleanup.load_config",
        lambda: {"retention_days": 30, "cleanup_on_startup": False}
    )

    backup = create_backup_with_age(
    tmp_path, "backup_antigo.zip", 40
    )

    monkeypatch.setattr("cleanup.get_backups", lambda: [backup])
    check_old_backups()

    assert backup.exists()


def test_check_old_backups_mixed(monkeypatch, tmp_path):

    monkeypatch.setattr(
        "cleanup.load_config",
        lambda: {"retention_days": 30, "cleanup_on_startup": False}
    )

    old_backup = create_backup_with_age(
    tmp_path, "backup_antigo.zip", 40
    )

    recent_backup = create_backup_with_age(
    tmp_path, "backup_recente.zip", 5
    )

    monkeypatch.setattr(
        "cleanup.get_backups",
        lambda: [old_backup, recent_backup]
    )

    check_old_backups()

    assert not old_backup.exists()
    assert recent_backup.exists()


def test_check_old_backups_missing_config(monkeypatch, tmp_path):
    backup = tmp_path / "backup_antigo.zip"
    backup.touch()

    monkeypatch.setattr("cleanup.load_config", lambda: None)
    monkeypatch.setattr("cleanup.get_backups", lambda: [backup])

    check_old_backups()

    assert backup.exists()


def test_check_old_backups_invalid_config(monkeypatch, tmp_path):
    backup = tmp_path / "backup_antigo.zip"
    backup.touch()

    def invalid_config():
        raise ValueError("Configuracao invalida")

    monkeypatch.setattr("cleanup.load_config", invalid_config)
    monkeypatch.setattr("cleanup.get_backups", lambda: [backup])

    check_old_backups()

    assert backup.exists()


def test_check_old_backups_unexpected_error(monkeypatch, capsys, caplog):
    monkeypatch.setattr(
        "cleanup.load_config",
        lambda: {"retention_days": 30, "cleanup_on_startup": False}
    )

    def raise_error():
        raise RuntimeError("Erro simulado")

    monkeypatch.setattr("cleanup.get_backups", raise_error)

    check_old_backups()

    captured = capsys.readouterr()

    assert any(
        record.exc_info is not None
        and "Erro inesperado durante a limpeza" in record.message
        for record in caplog.records
    )

    assert "Ocorreu um erro inesperado durante a limpeza" in captured.out