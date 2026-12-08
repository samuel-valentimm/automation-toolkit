
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import integrity


def test_verify_valid_backup(tmp_path):
    backup = tmp_path / "backup_valido.zip"

    with ZipFile(backup, "w") as zip_file:
        zip_file.writestr("arquivo.txt", "conteudo original")

    result = integrity.verify_backup(backup)

    assert result is True


def test_verify_empty_backup(tmp_path):
    backup = tmp_path / "backup_vazio.zip"

    with ZipFile(backup, "w"):
        pass

    result = integrity.verify_backup(backup)

    assert result is True

    
def test_verify_invalid_zip(tmp_path):
    backup = tmp_path / "backup_invalido.zip"
    backup.write_bytes(b"arquivo nao e um ZIP valido")

    result = integrity.verify_backup(backup)

    assert result is False


def test_verify_corrupted_file_inside_zip(tmp_path):
    backup = tmp_path / "backup_corrompido.zip"

    with ZipFile(backup, "w", ZIP_STORED) as zip_file:
        zip_file.writestr("arquivo.txt", "conteudo original")

    content = backup.read_bytes()
    corrupted_content = content.replace(
        b"conteudo original",
        b"conteudo alterado"
    )

    backup.write_bytes(corrupted_content)

    result = integrity.verify_backup(backup)

    assert result is False
