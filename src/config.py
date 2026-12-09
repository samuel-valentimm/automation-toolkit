from paths import config_file, config_backup_dir
from logger import logger
import json
import shutil
from datetime import datetime


DEFAULT_CONFIG = {
    "retention_days": 30,
    "cleanup_on_startup": False
}

ALLOWED_RETENTION_DAYS = [1, 3, 7, 15, 30, 60]


def backup_config():
    if not config_file.exists():
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_file = config_backup_dir / f"config_backup_{timestamp}.json"

    shutil.copy2(config_file, backup_file)

    logger.info(
        f"Backup da configuracao criado: {backup_file.name}"
    )

    return backup_file


def reset_config():
    backup_config()

    config = DEFAULT_CONFIG.copy()
    save_config(config)

    logger.warning("Configuracao restaurada para os valores padrao.")

    return config 


def save_config(config):
    if not validate_config(config):
        raise ValueError("Nao e possivel salvar uma configuracao invalda.")

    config_file.parent.mkdir(parents = True, exist_ok = True)
    
    with open(config_file, "w", encoding = "utf-8") as file:
        json.dump(config, file, indent = 4)

    logger.info(
        f"Configuracao salva | Retencao: {config['retention_days']} dias | "
        f"Limpeza automatica: {'Ativada' if config['cleanup_on_startup'] else 'Desativada'}"
    )


def load_config_raw():
    if not config_file.exists():
        return None

    try: 
        with open(config_file, "r", encoding = "utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError:
        logger.error("O arquivo de configuracao esta corrompido.")
        raise ValueError("O arquivo de configuracao esta corrompido.")
    

def load_config():
    config = load_config_raw()

    if config is None:
        return None

    if not validate_config(config):
        invalid_fields = get_invalid_config_fields(config)

        logger.error(
            f"Configuracao invalida | Campos: {', '.join(invalid_fields)}"
        )

        raise ValueError("Arquivo de configuracao possui valores invalidos.")

    return config


def get_invalid_config_fields(config):
    if not isinstance(config, dict):
        return ["estrutura"]

    invalid_fields = []

    retention_days = config.get("retention_days")
    cleanup_on_startup = config.get("cleanup_on_startup")

    if type(retention_days) is not int or retention_days not in ALLOWED_RETENTION_DAYS:
        invalid_fields.append("retention_days")

    if not isinstance(cleanup_on_startup, bool):
        invalid_fields.append("cleanup_on_startup")

    return invalid_fields


def repair_config(config):
    invalid_fields = get_invalid_config_fields(config)

    if "estrutura" in invalid_fields:
        raise ValueError("Nao e possivel corrigir individualmente uma configuracao com estrutura invalida.")

    repaired_config = config.copy()

    if "retention_days" in invalid_fields:
        repaired_config["retention_days"] = DEFAULT_CONFIG["retention_days"]

    if "cleanup_on_startup" in invalid_fields:
        repaired_config["cleanup_on_startup"] = DEFAULT_CONFIG["cleanup_on_startup"]

    backup_config()
    save_config(repaired_config)

    logger.warning(
        f"Configuracao recuperada | Campos corrigidos: {', '.join(invalid_fields)}"
    )

    return repaired_config


def validate_config(config):
    return not get_invalid_config_fields(config)