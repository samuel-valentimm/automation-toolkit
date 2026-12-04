from datetime import datetime, timedelta
from logger import logger
from config import load_config
from paths import backup_dir, metadata_dir


def get_backups():
    backups = list(backup_dir.glob("*.zip"))
    return backups


def get_backup_age(backup):
    modified_time = datetime.fromtimestamp(backup.stat().st_mtime)
    age = datetime.now() - modified_time

    if age < timedelta(0):
        logger.warning(
            f"Data de modificacao futura detectada: {backup.name}. "
            "Arquivo preservado por seguranca."
        )

        return None
    
    return age


def handle_empty_or_single_backup(backups, retention_days):
    if not backups:
        return True

    if len(backups) == 1:
        backup = backups[0]
        age = get_backup_age(backup)

        if age is None:
            return True
        
        if age > timedelta(days=retention_days):
            logger.warning(
                f"O unico backup esta fora do prazo. "
                f"Preservando por seguranca: {backup.name}"
            )

        return True

    return False


def classify_backups(backups, retention_days):
    latest_backup = max(backups, key = lambda backup: backup.stat().st_mtime)
    old_backups = []

    for backup in backups:
        age = get_backup_age(backup)

        if age is None:
            continue
        
        if backup == latest_backup:

            if age > timedelta(days = retention_days):
                logger.warning(
                    "Todos os backups estao fora do prazo. "
                    f"Preservando o mais recente: {backup.name}"
                )

        elif age > timedelta(days = retention_days):
            old_backups.append(backup) 

    return old_backups


def check_old_backups():

    try:
        config = load_config()

    except ValueError:
        logger.exception("Configuracao invalida. Limpeza cancelada.")
        return

    if config is None:
        logger.warning("Configuracao nao encontrada. Limpeza cancelada.")
        return

    retention_days = config["retention_days"]

    try:
        backups = get_backups()

        if handle_empty_or_single_backup(backups, retention_days):
            logger.info(
                "Resumo da limpeza | "
                f"Retencao: {retention_days} dias | "
                f"Backups encontrados: {len(backups)} | "
                f"Removidos: 0 | "
                f"Preservados: {len(backups)} | "
                f"Falhas: 0"
            )
            return

        old_backups = classify_backups(backups, retention_days)
        removed, failed = delete_old_backups(old_backups)
        preserved = len(backups) - removed - failed

        logger.info(
            "Resumo da limpeza | "
            f"Retencao: {retention_days} dias | "
            f"Backups encontrados: {len(backups)} | "
            f"Removidos: {removed} | "
            f"Preservados: {preserved} | "
            f"Falhas: {failed}"
        )

    except Exception:
        logger.exception("Erro inesperado durante a limpeza dos backups.")

        print(
            "\nOcorreu um erro inesperado durante a limpeza. "
            "Consulte o arquivo de log."
        )


def delete_old_backups(old_backups):
    removed = 0
    failed = 0

    for backup in old_backups:

        try:
            backup.unlink()
            removed += 1

        except FileNotFoundError:
            failed += 1
            logger.warning(
                f"Backup nao encontrado para exclusao: {backup.name}"
            )
            continue

        except OSError:
            failed += 1
            logger.exception(
                f"Erro ao remover o backup: {backup.name}"
            )
            continue

        metadata_path = metadata_dir / f"{backup.stem}.json"

        try:
            metadata_path.unlink()

        except FileNotFoundError:
            pass

        except OSError:
            logger.exception(
                f"Backup removido, mas nao foi possivel remover "
                f"os metadados: {metadata_path.name}"
            )

    return removed, failed