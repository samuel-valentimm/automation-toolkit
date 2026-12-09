
import logging
from contextlib import contextmanager


def format_size(size_bytes):
    if size_bytes >= 1024 ** 3:
        return f"{size_bytes / (1024 ** 3):.2f} GB"

    if size_bytes >= 1024 ** 2:
        return f"{size_bytes / (1024 ** 2):.2f} MB"

    if size_bytes >= 1024:
        return f"{size_bytes / 1024:.2f} KB"

    return f"{size_bytes} B"


def show_progress(current, total, prefix="Progresso", size_mode=False):
    if total <= 0:
        return

    percentage = (current / total) * 100
    bar_length = 30

    filled = int(bar_length * current // total)
    bar = "█" * filled + "░" * (bar_length - filled)

    if size_mode:
        progress_text = (
            f"({format_size(current)} / {format_size(total)})"
        )
    else:
        progress_text = f"({current}/{total})"

    print(
        f"\r{prefix}: [{bar}] "
        f"{percentage:.1f}% {progress_text}",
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