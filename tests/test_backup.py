import sys 
from zipfile import ZipFile
from pathlib import Path
import json
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import backup
from backup import create_backup


def test_create_backup_directory_not_found(tmp_path):
    source = tmp_path / "diretorio_inexistente"

    with pytest.raises(FileNotFoundError):
        create_backup(source)


def test_create_backup_not_a_directory(tmp_path):
    source = tmp_path / "arquivo.txt"
    source.touch()

    with pytest.raises(NotADirectoryError):
        create_backup(source)


def test_create_backup_empty_directory(tmp_path):
    source = tmp_path / "diretorio_vazio"
    source.mkdir()

    with pytest.raises(ValueError):
        create_backup(source)


def test_create_backup_success(tmp_path):
    source = tmp_path / "arquivos"
    source.mkdir()

    arquivo = source / "documento.txt"
    arquivo.write_text("Conteudo de teste")

    backup = create_backup(source)

    assert backup.exists()
    assert backup.suffix == ".zip"


def test_create_backup_metadata(tmp_path, monkeypatch):
    source = tmp_path / "arquivos"
    source.mkdir()
    (source / "documento.txt").write_text("Conteudo de teste")

    backup_dir = tmp_path / "backups"
    metadata_dir = tmp_path / "metadata"

    backup_dir.mkdir()
    metadata_dir.mkdir()

    monkeypatch.setattr(backup, "backup_dir", backup_dir)
    monkeypatch.setattr(backup, "metadata_dir", metadata_dir)

    backup_path = create_backup(source)

    metadata_path = metadata_dir / f"{backup_path.stem}.json"

    assert metadata_path.exists()

    with open(metadata_path, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    assert metadata["backup_name"] == backup_path.name
    assert metadata["source"] == str(source)
    assert metadata["file_count"] == 1
    assert metadata["size_bytes"] == backup_path.stat().st_size
    assert "created_at" in metadata


def test_create_backup_contains_files(tmp_path):
    source = tmp_path / "arquivos"
    source.mkdir()

    arquivo = source / "documento.txt"
    arquivo.write_text("Conteudo de teste")

    backup = create_backup(source)

    with ZipFile(backup, "r") as zip_file:
        assert "documento.txt" in zip_file.namelist()


def test_create_backup_preserves_directory_structure(tmp_path):
    source = tmp_path / "arquivos"
    subfolder = source / "documentos" / "relatorios"
    subfolder.mkdir(parents = True)

    arquivo = subfolder / "anual.txt"
    arquivo.write_text("Relatorio anual")

    backup = create_backup(source)

    with ZipFile(backup, "r") as zip_file:
        assert "documentos/relatorios/anual.txt" in zip_file.namelist()


def test_create_backup_error_cleanup(monkeypatch, tmp_path):
    source = tmp_path / "arquivos"
    source.mkdir()
    (source / "documento.txt").write_text("Teste")

    created_backup_paths = []

    def simulate_error(path, *args, **kwargs):
        path = Path(path)
        path.touch()
        created_backup_paths.append(path)

        raise OSError("Erro simulado")

    monkeypatch.setattr(backup, "ZipFile", simulate_error)

    with pytest.raises(OSError, match = "Erro simulado"):
        create_backup(source)

    assert len(created_backup_paths) == 1
    assert not created_backup_paths[0].exists()


def test_create_backup_metadata_error_cleanup(monkeypatch, tmp_path):
    source = tmp_path / "arquivos"
    source.mkdir()
    (source / "documento.txt").write_text("Teste")

    backup_dir = tmp_path / "backups"
    metadata_dir = tmp_path / "metadata"

    backup_dir.mkdir()
    metadata_dir.mkdir()

    monkeypatch.setattr(backup, "backup_dir", backup_dir)
    monkeypatch.setattr(backup, "metadata_dir", metadata_dir)

    def simulate_error(*args, **kwargs):
        raise OSError("Erro ao salvar metadados")

    monkeypatch.setattr(backup.json, "dump", simulate_error)

    with pytest.raises(OSError, match="Erro ao salvar metadados"):
        create_backup(source)

    assert list(backup_dir.iterdir()) == []
    assert list(metadata_dir.iterdir()) == []