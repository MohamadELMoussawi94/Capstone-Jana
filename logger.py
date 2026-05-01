"""Shared colored logger for the Capstone Q&A app."""

import logging
import sys


class ColorFormatter(logging.Formatter):
    """ANSI-colored log formatter."""

    COLORS = {
        logging.DEBUG:    "\033[36m",     # Cyan
        logging.INFO:     "\033[32m",     # Green
        logging.WARNING:  "\033[33m",     # Yellow
        logging.ERROR:    "\033[31m",     # Red
        logging.CRITICAL: "\033[1;31m",   # Bold Red
    }
    RESET = "\033[0m"
    BOLD = "\033[1m"

    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelno, self.RESET)
        levelname = f"{color}{record.levelname:<8}{self.RESET}"
        name = f"\033[35m{record.name}\033[0m"  # Magenta for logger name
        message = record.getMessage()
        return f"{levelname} {name} │ {message}"


def get_logger(name: str, level: int = logging.DEBUG) -> logging.Logger:
    """Return a colored console logger with the given name."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(ColorFormatter())
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger
