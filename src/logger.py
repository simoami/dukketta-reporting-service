from pythonjsonlogger import jsonlogger
from logging.config import dictConfig
import src.utils.context as context
import logging

class TxnJsonFormatter(jsonlogger.JsonFormatter):

    def add_fields(self, log_record, record, message_dict):
        record.type = 'TxnError' if record.levelname == 'ERROR' else 'TxnLog'
        record.transaction_id = context.get("X-Request-ID")
        _super = super(TxnJsonFormatter, self)
        return _super.add_fields(log_record, record, message_dict)


def configure(config):

    log_config = {
        'version': 1,
        'formatters': {
            'json': {
                '()': TxnJsonFormatter,
                'fmt': '%(levelname)s %(name)s %(transaction_id)s %(type)s %(asctime)s %(message)s'
            },
        },
        'handlers': {
            'console': {
                'level': config.log_level,
                'formatter': 'json',
                'class': 'logging.StreamHandler',
            },
        },
        'root': {
            'handlers': ['console'],
            'level': config.log_level,
        },
        'loggers': {
            'app': {
                'handlers': ['console'],
                'level': config.log_level,
                'propagate': True,
            }
        }
    }

    dictConfig(log_config)
    logging.getLogger('joblib').setLevel(logging.DEBUG)


