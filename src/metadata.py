import json
from pathlib import Path
from paths import metadata_dir
from logger import logger
from datetime import datetime


def validate_metadata(metadata):
    if not isinstance(metadata, dict):
        return False

    required_fields = {
        "backup_name",
        "source",
        "created_at",
        "file_count",
        "size_bytes"
    }

    if not required_fields.issubset(metadata):
        return False

    if not isinstance(metadata["backup_name"], str) or not metadata["backup_name"]:
        return False

    if not isinstance(metadata["source"], str) or not metadata["source"]:
        return False

    if not isinstance(metadata["created_at"], str):
        return False

    try:
        datetime.fromisoformat(metadata["created_at"])
    except ValueError:
        return False

    for field in ("file_count", "size_bytes"):
        value = metadata[field]

        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            return False

    return True


def load_metadata(backup_name):
    metadata_path = metadata_dir / f"{Path(backup_name).stem}.json"

    if not metadata_path.exists():
        return None

    try:
        with open(metadata_path, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        if not validate_metadata(metadata):
            logger.warning(
                f"Metadados invalidos para o backup {backup_name}."
            )
            return None

        if metadata["backup_name"] != backup_name:
            logger.warning(
                f"Nome do backup divergente nos metadados: {backup_name}."
            )
            return None

        return metadata

    except (json.JSONDecodeError, OSError) as error:
        logger.warning(
            f"Nao foi possivel ler os metadados de {backup_name}: {error}"
        )
        return None


def load_all_metadata():
    metadata_list = []

    for metadata_path in metadata_dir.glob("*.json"):
        backup_name = f"{metadata_path.stem}.zip"
        metadata = load_metadata(backup_name)

        if metadata is not None:
            metadata_list.append(metadata)

    return metadata_list