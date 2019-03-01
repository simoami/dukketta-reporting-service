import logging
from src.logger import configure as configure_logger


class Config(dict):
    log_level: str


def test_configure_logger():
    config = Config()
    config.log_level = 'INFO'
    configure_logger(config)

    assert type(logging.getLogger('app').handlers[0]).__name__ == 'StreamHandler'
    assert type(logging.getLogger('app').handlers[0].formatter).__name__ == 'TxnJsonFormatter'
    assert logging.getLogger('app').level == logging.INFO


def test_configure_logger_debug():
    config = Config()
    config.log_level = 'DEBUG'
    configure_logger(config)

    assert type(logging.getLogger('app').handlers[0]).__name__ == 'StreamHandler'
    assert type(logging.getLogger('app').handlers[0].formatter).__name__ == 'TxnJsonFormatter'
    assert logging.getLogger('app').level == logging.DEBUG

