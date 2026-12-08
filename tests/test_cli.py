import sys
import os
import pytest
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import cli
import metadata

def mock_invalid_config():
    raise ValueError("Configuracao invalida")


@pytest.mark.parametrize(
    "choice, expected_reset, expected_result",
    [
        ("1", True, True),
        ("2", False, None)
    ]
)
def test_recovery_corrupted_config(
    monkeypatch, choice, expected_reset, expected_result
):

    def mock_load_config_raw():
        raise ValueError("O arquivo de configuracao esta corrompido.")

    reset_called = False

    def mock_reset_config():
        nonlocal reset_called
        reset_called = True

    monkeypatch.setattr(cli, "load_config_raw", mock_load_config_raw)
    monkeypatch.setattr(cli, "reset_config", mock_reset_config)
    monkeypatch.setattr("builtins.input", lambda _: choice)

    result = cli.run_config_recovery()

    assert reset_called is expected_reset
    assert result is expected_result


@pytest.mark.parametrize(
    "choice, expected_action, expected_result",
    [
        ("1", "repair", True),
        ("2", "reset", True),
        ("3", None, None)
    ]
)
def test_recovery_invalid_field(
    monkeypatch, choice, expected_action, expected_result
):
    
    settings = {
        "retention_days": 90,
        "cleanup_on_startup": True
    }

    actions = []

    monkeypatch.setattr(cli, "load_config_raw", lambda: settings)
    monkeypatch.setattr(cli, "get_invalid_config_fields", lambda _: ["retention_days"])
    monkeypatch.setattr("builtins.input", lambda _: choice)

    monkeypatch.setattr(
        cli, "repair_config", lambda _: actions.append("repair")
    )

    monkeypatch.setattr(
        cli, "reset_config", lambda: actions.append("reset")
    )

    result = cli.run_config_recovery()

    if expected_action is None:
        assert actions == []
    else:
        assert actions == [expected_action]

    assert result is expected_result


@pytest.mark.parametrize(
    "choice, expected_reset, expected_result",
    [
        ("1", True, True),
        ("2", False, None)
    ]
)
def test_recovery_invalid_structure(
    monkeypatch, choice, expected_reset, expected_result
):
    
    settings = []

    reset_called = False

    def mock_reset_config():
        nonlocal reset_called
        reset_called = True

    monkeypatch.setattr(cli, "load_config_raw", lambda: settings)
    monkeypatch.setattr(cli, "get_invalid_config_fields", lambda _: ["estrutura"])
    monkeypatch.setattr(cli, "reset_config", mock_reset_config)
    monkeypatch.setattr("builtins.input", lambda _: choice)

    result = cli.run_config_recovery()

    assert reset_called is expected_reset
    assert result is expected_result


def test_recovery_with_valid_config(monkeypatch):
    settings = {
        "retention_days": 30,
        "cleanup_on_startup": False
    }

    monkeypatch.setattr(cli, "load_config_raw", lambda: settings)
    monkeypatch.setattr(cli, "get_invalid_config_fields", lambda _: [])

    monkeypatch.setattr(
        "builtins.input",
        lambda _: pytest.fail("Nenhuma opcao deveria ser solicitada.")
    )

    result = cli.run_config_recovery()

    assert result is None


def test_recovery_without_config(monkeypatch):
    monkeypatch.setattr(cli, "load_config_raw", lambda: None)

    monkeypatch.setattr(
        "builtins.input",
        lambda _: pytest.fail("Nenhuma opcao deveria ser solicitada.")
    )

    result = cli.run_config_recovery()

    assert result is None


@pytest.mark.parametrize(
    "choices, recovery_result, expected_menus",
    [
        (["4"], None, ["restricted"]),
        (["3", "6"], True, ["restricted", "normal"]),
        (["3", "4"], None, ["restricted", "restricted"])
    ]
)
def test_main_restricted_mode(
    monkeypatch, choices, recovery_result, expected_menus
):

    monkeypatch.setattr(cli, "load_config", mock_invalid_config)

    menu_calls = []

    monkeypatch.setattr(
        cli, "show_restricted_menu",
        lambda: menu_calls.append("restricted")
    )

    monkeypatch.setattr(
        cli, "show_menu",
        lambda: menu_calls.append("normal")
    )

    iter_choices = iter(choices)
    monkeypatch.setattr(
        cli, "get_user_choice",
        lambda: next(iter_choices)
    )

    monkeypatch.setattr(
        cli, "run_config_recovery",
        lambda: recovery_result
    )

    monkeypatch.setattr(
        cli, "check_old_backups",
        lambda: pytest.fail("A limpeza automatica nao deveria ser executada.")
    )

    cli.main()

    assert menu_calls == expected_menus


def test_main_runs_automatic_cleanup(monkeypatch):
    settings = {
        "retention_days": 30,
        "cleanup_on_startup": True
    }

    monkeypatch.setattr(cli, "load_config", lambda: settings)

    cleanup_called = False

    def mock_cleanup():
        nonlocal cleanup_called
        cleanup_called = True

    monkeypatch.setattr(cli, "check_old_backups", mock_cleanup)

    monkeypatch.setattr(cli, "show_menu", lambda: None)
    monkeypatch.setattr(cli, "get_user_choice", lambda: "6")

    cli.main()

    assert cleanup_called is True


def test_select_backup_directory(monkeypatch):
    selected_path = "C:/Users/Public"

    monkeypatch.setattr(
        cli.filedialog,
        "askdirectory",
        lambda title: selected_path
    )

    result = cli.select_backup_directory()

    assert result == selected_path


def test_run_backup_cancel_selection(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "2")
    monkeypatch.setattr(cli, "select_backup_directory", lambda: "")

    monkeypatch.setattr(
        cli, "create_backup",
        lambda _: pytest.fail("O backup nao deveria ser criado.")
    )

    cli.run_backup()


def test_run_backup_manual_path(monkeypatch):
    source = "C:/Users/Public"
    expected_backup = "C:/backups/backup_teste.zip"

    inputs = iter(["1", source])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_create_backup(path):
        assert path == source
        return expected_backup

    monkeypatch.setattr(cli, "create_backup", mock_create_backup)

    cli.run_backup()


def test_run_status(monkeypatch, capsys):
    monkeypatch.setattr(
        "cli.load_config",
        lambda: {
            "retention_days": 30,
            "cleanup_on_startup": False
        }
    )

    monkeypatch.setattr("cli.get_backups", lambda: [])
    monkeypatch.setattr(cli, "load_all_metadata", lambda: [])

    cli.run_status()

    captured = capsys.readouterr()

    assert "Configuracao: Valida" in captured.out
    assert "Periodo de retencao: 30 dias" in captured.out
    assert "Limpeza automatica: Desativada" in captured.out
    assert "Quantidade de backups: 0" in captured.out
    assert "Backup mais recente: Nenhum" in captured.out


def test_run_status_invalid_config(monkeypatch, capsys):
    def raise_error():
        raise ValueError("Configuracao invalida")

    monkeypatch.setattr("cli.load_config", raise_error)
    monkeypatch.setattr("cli.get_backups", lambda: [])
    monkeypatch.setattr(cli, "load_all_metadata", lambda: [])

    cli.run_status()

    captured = capsys.readouterr()

    assert "Configuracao: Invalida" in captured.out
    assert "Quantidade de backups: 0" in captured.out


def test_run_status_missing_config(monkeypatch, capsys):
    monkeypatch.setattr("cli.load_config", lambda: None)
    monkeypatch.setattr("cli.get_backups", lambda: [])
    monkeypatch.setattr(cli, "load_all_metadata", lambda: [])

    cli.run_status()

    captured = capsys.readouterr()

    assert "Configuracao: Nao configurada" in captured.out
    assert "Quantidade de backups: 0" in captured.out


def test_run_status_with_backups(monkeypatch, capsys, tmp_path):
    backup1 = tmp_path / "backup_1.zip"
    backup2 = tmp_path / "backup_2.zip"

    backup1.write_bytes(b"12345")
    backup2.write_bytes(b"1234567890")

    os.utime(backup1, (1000000000, 1000000000))
    os.utime(backup2, (1100000000, 1100000000))

    monkeypatch.setattr(
        "cli.load_config",
        lambda: {
            "retention_days": 30,
            "cleanup_on_startup": False
        }
    )
    monkeypatch.setattr(
        "cli.get_backups",
        lambda: [backup1, backup2]
    )
    monkeypatch.setattr(cli, "load_all_metadata", lambda: [])

    cli.run_status()

    captured = capsys.readouterr()

    assert "Quantidade de backups: 2" in captured.out
    assert "Backup mais recente:" in captured.out
    assert "Data do ultimo backup:" in captured.out
    assert "Espaco ocupado: 0.01 KB" in captured.out
    assert "backup_2.zip" in captured.out


def test_run_integrity_check_without_backups(monkeypatch, capsys):
    monkeypatch.setattr(cli, "get_backups", lambda: [])

    monkeypatch.setattr(
        cli,
        "verify_backup",
        lambda _: pytest.fail("Nenhum backup deveria ser verificado.")
    )

    cli.run_integrity_check()

    captured = capsys.readouterr()

    assert "Nenhum backup encontrado para verificar." in captured.out


def test_run_integrity_check_with_backups(monkeypatch, capsys, tmp_path):
    backup1 = tmp_path / "backup_valido.zip"
    backup2 = tmp_path / "backup_corrompido.zip"

    backup1.touch()
    backup2.touch()

    monkeypatch.setattr(
        cli, "get_backups",
        lambda: [backup1, backup2]
    )

    results = iter([True, False])

    monkeypatch.setattr(
        cli, "verify_backup",
        lambda _: next(results)
    )

    cli.run_integrity_check()

    captured = capsys.readouterr()

    assert "Backups verificados: 2" in captured.out
    assert "Backups integros: 1" in captured.out
    assert "Backups corrompidos ou nao verificaveis: 1" in captured.out