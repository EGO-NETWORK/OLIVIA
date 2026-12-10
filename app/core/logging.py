"""Logging setup for the OLIVIA application."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

_ALLOWED_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


def configure_logging(
    level: str,
    log_directory: str | Path = "logs",
) -> logging.Logger:
    """Configure console and rotating-file logging without duplicate handlers."""
    normalized_level = level.strip().upper()
    if normalized_level not in _ALLOWED_LEVELS:
        allowed = ", ".join(sorted(_ALLOWED_LEVELS))
        raise ValueError(f"Invalid log level. Choose one of: {allowed}.")

    logger = logging.getLogger("olivia")
    logger.setLevel(normalized_level)
    logger.propagate = False

    if not logger.handlers:
        directory = Path(log_directory)
        directory.mkdir(parents=True, exist_ok=True)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        file_handler = RotatingFileHandler(
            directory / "olivia.log",
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    for handler in logger.handlers:
        handler.setLevel(normalized_level)

    return logger
