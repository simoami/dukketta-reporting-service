import json
from typing import List
from decimal import Decimal

from src.models import InputFlowContainer, ReportOutputItem
from src.utils.common import checksum

memory_cache = {}


class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, set):
            return list(obj)
        return json.JSONEncoder.default(self, obj)

class CacheService:

    @staticmethod
    def get_string(hash_key: str) -> str:
        return memory_cache[hash_key] if hash_key in memory_cache else None

    @staticmethod
    def set_string(hash_key: str, value: str):
        memory_cache[hash_key] = value

    @staticmethod
    def get_dict(hash_key: str) -> dict:
        value = CacheService.get_string(hash_key)
        return json.load(value) if hash_key in memory_cache else None

    @staticmethod
    def set_dict(hash_key: str, value: dict):
        memory_cache[hash_key] = json.dumps(value, sort_keys=True).encode('utf-8')

    @staticmethod
    def get_flow_report(flow_container: InputFlowContainer, report_type: str, period: str, total_decimals: int = 0, offset: int = 0) -> List[ReportOutputItem]:

        blob = json.dumps({
            'data': flow_container.flow.to_dict(),
            'report': report_type,
            'period': period,
            'offset': offset,
            'total_decimals': total_decimals
        }, sort_keys=True, cls=JSONEncoder).encode('utf-8')
        hash_key = checksum(blob)

        value = CacheService.get_dict(hash_key)
        return value

    @staticmethod
    def set_flow_report(hash_key: str, value: dict):
        memory_cache[hash_key] = json.dumps(value, sort_keys=True).encode('utf-8')

