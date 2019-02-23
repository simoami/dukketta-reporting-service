from distutils.util import strtobool
from datetime import datetime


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
