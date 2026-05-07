import logging
import os

def setup_logger(name="PHY_Test"):
    """Configures a logger that outputs to both console and a file."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Create logs directory if it doesn't exist
    if not os.path.exists('logs'):
        os.makedirs('logs')

    # Define log format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # File Handler: Saves all detailed logs
    fh = logging.FileHandler('logs/test_session.log')
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(formatter)

    # Console Handler: Shows important info in Terminal
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)

    # Avoid duplicate handlers if setup is called multiple times
    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)

    return logger