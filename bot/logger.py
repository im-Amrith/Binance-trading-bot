"""Logging configuration and setup."""
import logging
import sys
from pathlib import Path

# Define the root of the project to place the log file (trading_bot directory)
project_root = Path(__file__).parent.parent
log_file_path = project_root / "trading_bot_stop_market.log"

# Create a logger instance
logger = logging.getLogger("trading_bot")
logger.setLevel(logging.INFO)

# Define the log format
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# Setup File Handler
file_handler = logging.FileHandler(log_file_path)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# Setup Stream Handler for terminal console
stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setLevel(logging.INFO)
stream_handler.setFormatter(formatter)

# Add handlers to the logger, avoiding duplicate handlers
if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

