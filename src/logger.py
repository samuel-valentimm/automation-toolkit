import logging
from paths import log_dir
from colorama import Fore, Style, init

init()

log_file = log_dir / "automation.log"


class ColoredFormatter(logging.Formatter):
    COLORS = {
        logging.INFO: Fore.GREEN,
        logging.WARNING: Fore.YELLOW,
        logging.ERROR: Fore.RED
    }

    def format(self, record):
        color = self.COLORS.get(record.levelno, "")
        message = super().format(record)

        return f"{color}{message}{Style.RESET_ALL}"

    
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

for handler in logging.getLogger().handlers:
    if isinstance(handler, logging.StreamHandler) and not isinstance(
        handler, logging.FileHandler
    ):
        handler.setFormatter(
            ColoredFormatter(
                "%(asctime)s - %(levelname)s - %(message)s"
            )
        )

logger = logging.getLogger("automation")