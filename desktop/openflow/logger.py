"""OpenFlow PC - Logging System
Registra eventi e diagnostica in ~/.openflow/openflow.log
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path.home() / ".openflow"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "openflow.log"

logger = logging.getLogger("OpenFlow")
logger.setLevel(logging.INFO)

if not logger.handlers:
    # Handler su file rotante (5 MB, 3 copie)
    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8")
    file_fmt = logging.Formatter("[%(asctime)s] [%(levelname)s] [%(threadName)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    file_handler.setFormatter(file_fmt)
    logger.addHandler(file_handler)

    # Handler console (se attiva)
    console_handler = logging.StreamHandler()
    console_fmt = logging.Formatter("[OpenFlow] [%(levelname)s] %(message)s")
    console_handler.setFormatter(console_fmt)
    logger.addHandler(console_handler)
