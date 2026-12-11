import logging
from pathlib import Path


LOG_FILE = Path("taskmind.log")


def _configure_logger() -> logging.Logger:
    logger = logging.getLogger("taskmind")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        logger.addHandler(handler)

    return logger


LOGGER = _configure_logger()


def log_event(event: str) -> None:
    """Registra apenas eventos técnicos, nunca prompts ou credenciais."""
    LOGGER.info("event=%s", event)
