import json
import logging
from typing import List
from decimal import Decimal

from src.models import InputFlowContainer, ReportOutputItem
from src.utils.common import checksum

logger = logging.getLogger('app.services.cache_service')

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
    def is_cached(hash_key):
        return hash_key in memory_cache

    @staticmethod
    def get_string(hash_key: str) -> str:
        if not CacheService.is_cached(hash_key):
            return None
        logger.info('found data in cache for $s', hash_key)
        return memory_cache[hash_key]

    @staticmethod
    def set_string(hash_key: str, value: str):
        logger.info('store data in cache for $s', hash_key)
        memory_cache[hash_key] = value

    @staticmethod
    def get_dict(hash_key: str) -> dict:
        value = CacheService.get_string(hash_key)
        return json.load(value) if hash_key in memory_cache else None

    @staticmethod
    def set_dict(hash_key: str, value: dict):
        memory_cache[hash_key] = json.dumps(value, sort_keys=True, cls=JSONEncoder).encode('utf-8')

    @staticmethod
    def get_flow_report(flow_container: InputFlowContainer, report_type: str, period: str, total_decimals: int = 0, offset: int = 0) -> List[ReportOutputItem]:
        hash_key = CacheService.generate_hash_key(flow_container, report_type, period, total_decimals, offset)
        if not CacheService.is_cached(hash):
            return None
        value = CacheService.get_dict(hash_key)
        return value

    @staticmethod
    def set_flow_report(value, flow_container: InputFlowContainer, report_type: str, period: str, total_decimals: int = 0, offset: int = 0):
        blob = json.dumps({
            'data': flow_container.flow.to_dict(),
            'report': report_type,
            'period': period,
            'offset': offset,
            'total_decimals': total_decimals
        }, sort_keys=True, cls=JSONEncoder).encode('utf-8')
        hash_key = checksum(blob)
        CacheService.set_dict(hash_key, value)


    @staticmethod
    def generate_hash_key(flow_container: InputFlowContainer, report_type: str, period: str, total_decimals: int = 0, offset: int = 0) -> str:
        blob = json.dumps({
            'data': flow_container.flow.to_dict(),
            'report': report_type,
            'period': period,
            'offset': offset,
            'total_decimals': total_decimals
        }, sort_keys=True, cls=JSONEncoder).encode('utf-8')
        return checksum(blob)
