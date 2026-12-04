from logger import logger
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from datetime import datetime
from paths import backup_dir, metadata_dir
import json


def create_backup(source):
    source_path = Path(source)

    if not source_path.exists():
        raise FileNotFoundError("Diretorio de origem nao encontrado.")

    if not source_path.is_dir():
        raise NotADirectoryError("O caminho informado nao e um diretorio.")

    created_at = datetime.now()
    timestamp = created_at.strftime("%Y%m%d_%H%M%S_%f")
    backup_name = f"backup_{timestamp}.zip"
    backup_path = backup_dir / backup_name
    metadata_path = metadata_dir / f"{backup_path.stem}.json"

    files = [file for file in source_path.rglob("*") if file.is_file()]

    if not files:
        raise ValueError("O diretorio nao possui arquivos para o backup.")

    try:
        logger.info(
            f"Iniciando backup | Origem: {source_path} | "
            f"Arquivos encontrados: {len(files)}"
        )

        with ZipFile(backup_path, "w", ZIP_DEFLATED) as zip_file:
            for file in files:
                zip_file.write(file, file.relative_to(source_path))

        backup_size = backup_path.stat().st_size

        metadata = {
            "backup_name": backup_path.name,
            "source": str(source_path),
            "created_at": created_at.isoformat(timespec = "seconds"),
            "file_count": len(files),
            "size_bytes": backup_size
        }

        with open(metadata_path, "w", encoding = "utf-8") as file:
            json.dump(metadata, file, indent = 4, ensure_ascii = False)

        if backup_size >= 1024 * 1024:
            size_display = f"{backup_size / (1024 * 1024):.2f} MB"
        else:
            size_display = f"{backup_size / 1024:.2f} KB"

        logger.info(
            f"Backup criado com sucesso: {backup_path.name} | "
            f"Arquivos incluídos: {len(files)} | "
            f"Tamanho: {size_display}"
        )

    except Exception:
        logger.exception("Erro ao criar o backup.")

        if backup_path.exists():
             backup_path.unlink()
             logger.info("Arquivo de backup incompleto removido!")

        if metadata_path.exists():
            metadata_path.unlink()
            logger.info("Arquivo de metadados incompleto removido!")

        raise

    return backup_path