from zipfile import ZipFile, BadZipFile
from logger import logger
import zlib


def verify_backup(backup):
    try:
        with ZipFile(backup, "r") as zip_file:
            corrupted_file = zip_file.testzip()

        if corrupted_file is not None:
            logger.error(
                f"Arquivo corrompido no backup {backup.name}: "
                f"{corrupted_file}"
            )
            return False

        logger.info(
            f"Integridade confirmada: {backup.name}"
        )
        return True

    except (BadZipFile, OSError, RuntimeError, EOFError, zlib.error) as error:
        logger.error(
            f"Falha na verificacao do backup {backup.name}: {error}"
        )
        return False