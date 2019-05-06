from distutils.util import strtobool
from datetime import datetime
from hashlib import md5
import decimal

MONTHS_IN_YEAR = 12

def parse_ymd(date: str):
    if len(date) == 7:
        date = date + '-01'
    try:
        return datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return datetime.strptime(date, "%Y-%m")


def is_true(strval: str):
    return bool(strtobool(strval or '0'.lower()))


def element(lst: list, index: int, default=0):
    return lst[index] if index < len(lst) else default


def element_or_last(lst: list, index: int):
    last_idx = len(lst) - 1
    last = lst[last_idx] if last_idx >= 0 else 0
    return element(lst, index, last)


def diff_month(d1: datetime, d2: datetime):
    return (d1.year - d2.year) * 12 + d1.month - d2.month


def find_by_id(lst: list, id, defaultvalue=None):
    return next((x for x in lst if x.id == id), defaultvalue)


def checksum(data: str):
    return md5(data).hexdigest()


def decimal_round(f, round=decimal.ROUND_HALF_UP, precision=2):
    """
    This function rounds the passed float to 2 decimal places.
    """
    quantize = decimal.Decimal(str(1/(10**precision) if precision > 0 else 0))
    if not isinstance(f, decimal.Decimal):
        f = decimal.Decimal(str(f))
    return f.quantize(quantize, rounding=round)


def dollar(f, round=decimal.ROUND_CEILING, precision=2):
    """
    This function rounds the passed float to 2 decimal places.
    """
    return decimal_round(f, round, precision)

