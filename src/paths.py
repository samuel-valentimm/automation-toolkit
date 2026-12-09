from pathlib import Path

documents_dir = Path.home() / "Documents"

data_dir = documents_dir / "Automation Toolkit"
backup_dir = data_dir / "backups"
config_backup_dir = data_dir / "config_backups"
log_dir = data_dir / "logs"
config_file = data_dir / "config.json"
metadata_dir = data_dir / "metadata"

data_dir.mkdir(parents = True, exist_ok = True)
backup_dir.mkdir(parents = True, exist_ok = True)
config_backup_dir.mkdir(exist_ok = True)
log_dir.mkdir(exist_ok = True)
metadata_dir.mkdir(exist_ok = True)