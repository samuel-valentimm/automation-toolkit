from logger import logger
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from datetime import datetime
from paths import backup_dir, metadata_dir
from progress import show_progress, suppress_console_logs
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

        
        total_size = sum(file.stat().st_size for file in files)
        processed_size = 0
        chunk_size = 1024 * 1024  # 1 MB

        with ZipFile(backup_path, "w", ZIP_DEFLATED) as zip_file:
            with suppress_console_logs():
                for file in files:
                    relative_path = file.relative_to(source_path)

                    zip_info = ZipInfo.from_file(
                        file,
                        relative_path.as_posix()
                    )
                    zip_info.compress_type = ZIP_DEFLATED

                    with file.open("rb") as source_file:
                        with zip_file.open(zip_info, "w") as zip_entry:
                            while True:
                                chunk = source_file.read(chunk_size)

                                if not chunk:
                                    break

                                zip_entry.write(chunk)
                                processed_size += len(chunk)

                                show_progress(
                                    processed_size,
                                    total_size,
                                    prefix="Criando backup",
                                    size_mode=True
                                )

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