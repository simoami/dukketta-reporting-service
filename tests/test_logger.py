import logging
from src.logger import configure as configure_logger


def test_configure_logger():
    configure_logger()
    assert type(logging.getLogger().handlers[0]).__name__ == 'StreamHandler'
    assert type(logging.getLogger().handlers[0].formatter).__name__ == 'ColorFormatter'
    assert logging.getLogger().level == 20


def test_configure_logger_debug():
    configure_logger(True)
    assert type(logging.getLogger().handlers[0]).__name__ == 'StreamHandler'
    assert type(logging.getLogger().handlers[0].formatter).__name__ == 'ColorFormatter'
    assert logging.getLogger().level == 10

