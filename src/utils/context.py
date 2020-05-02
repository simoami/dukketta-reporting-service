import asyncio
from builtins import KeyError, AttributeError


def get(key, default=None):
    try:
        return asyncio.Task.current_task().context[key]
    except (KeyError, AttributeError):
        return default


def set(key, value):
    try:
        asyncio.Task.current_task().context[key] = value
    except AttributeError:
        asyncio.Task.current_task().context = {key: value}
