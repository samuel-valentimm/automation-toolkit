import logging
from contextlib import contextmanager


def show_progress(current, total, prefix="Progresso"):
    if total <= 0:
        return

    percentage = (current / total) * 100
    bar_length = 30

    filled = int(bar_length * current // total)
    bar = "█" * filled + "░" * (bar_length - filled)

    print(
        f"\r{prefix}: [{bar}] "
        f"{percentage:.1f}% ({current}/{total})",
        end="",
        flush=True
    )

    if current >= total:
        print()


@contextmanager
def suppress_console_logs():
    root_logger = logging.getLogger()

    console_handlers = [
        handler
        for handler in root_logger.handlers
        if isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
    ]

    previous_levels = [
        handler.level for handler in console_handlers
    ]

    try:
        for handler in console_handlers:
            handler.setLevel(logging.WARNING)

        yield

    finally:
        for handler, level in zip(
            console_handlers, previous_levels
        ):
            handler.setLevel(level)