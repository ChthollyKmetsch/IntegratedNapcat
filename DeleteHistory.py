import logging
from pathlib import Path

import FilesOp

LOG_FILE = Path.cwd() / "delete_history.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [DeleteHistory] %(levelname)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_FILE, encoding="utf-8")
    ],
)

if __name__ == "__main__":
    logging.info("Delete history task started.")
    try:
        FilesOp.deleteHistory()
        logging.info("History deleted successfully.")
    except Exception:
        logging.exception("Failed to delete history.")
        raise