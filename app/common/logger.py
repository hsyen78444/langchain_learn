import logging
import sys
import sys

LOG_FORMAT = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format=LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout), # log to console
            # logging.FileHandler("app.log"), # log to file if needed
        ]
    )

logger = logging.getLogger("personal_chef_app")