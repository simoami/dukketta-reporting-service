from itertools import accumulate
from typing import Sequence, Iterable, List, Union
from math import ceil
from src.utils.common import element, diff_month, parse_ymd, find_by_id
from src.models import Flow, ReportEntity, ReportAssembly

Number = Union[float, int]


def aggregate_to_yearly(monthly: Sequence[float]) -> List[float]:
    """
    Aggregate the input array into a yearly array
    :param monthly: The input array with monthly values
    :return: The output array with yearly values
    """
    yearly = []
    while len(monthly) > 0:
        year, monthly = sum(monthly[:12]), monthly[12:]
        yearly.append(year)
    return yearly


def aggregate_to_quarterly(monthly: Sequence[float]) -> List[float]:
    """
    Aggregate the input array into a quarterly array
    :param monthly: The input array with monthly values
    :return: The output array with quarterly values
    """
    quarterly = []
    while len(monthly) > 0:
        quarter, monthly = sum(monthly[:4]), monthly[4:]
        quarterly.append(quarter)
    return quarterly


def split_to_monthly(yearly: Sequence[Number], allocation: Sequence[float]) -> List[Number]:
    """
    Convert a yearly array to monthly given the allocation breakdown array
    :param yearly: the yearly array
    :param allocation: The seasonality array
    :return: The output array with monthly values after applying seasonality
    """
    monthly = []
    for i in range(len(yearly) * 12):
        monthly.append(yearly[i // 12] * get_allocation(allocation, i) / 100)
    return yearly


def get_allocation(allocation: Sequence[float], index: int) -> float:
    """
    get an element from the seasonality array. When the index is out of bounds,
    return an element from the last 12 month period
    :param allocation: the seasonality array. Its length must be in multiples of 12
    :param index: the zero based month to get the seasonality allocation percentage for
    :return: the seasonality allocation percentage
    """
    # todo ensure allocation list is a multiple of 12
    last_allocation = allocation[-12:]
    return element(allocation, index, last_allocation[index % 12])


def useful_len(arr: Iterable[Number]) -> int:
    """
    Returns the length of the input array without the zero padding on the right
    :param arr: the input array
    :return: the length of the array without the right padding
    """
    var = len(arr)
    while var > 0:
        if arr[var - 1] != 0:
            break
        var = var - 1
    return var


def pad(lst: List[Number], left_pad: int = 0, right_pad: int = 0, fillvalue: Number = 0) -> List[Number]:
    """
    Pads a given array with the specified lengths
    :param arr: The source array to pad
    :param left_pad: The amount of padding to apply to the left
    :param right_pad: The amount of padding to apply to the right
    :param fillvalue: the value to pad with. Defaults to 0
    :return: The padded array
    """
    return [fillvalue] * left_pad + lst + [fillvalue] * right_pad


def fix_length(lst: List[Number], length: int, fillvalue: Number = 0) -> List[Number]:
    """
    Pads a given array to the specified length
    :param arr: The source array to pad
    :param left_pad: The amount of padding to apply to the left
    :param right_pad: The amount of padding to apply to the right
    :param fillvalue: the value to pad with. Defaults to 0
    :return: The padded array
    """
    return lst[:length] + [fillvalue]*(length-len(lst))


def negate_list(lst: List[Number]) -> List[Number]:
    return [-x if x != 0 else 0 for x in lst]


def sum_lists(list1: Sequence[Number], list2: Sequence[float], fillvalue: float = 0) -> List[float]:
    max_len = max(len(list1), len(list2))
    return [sum(x) for x in zip(fix_length(list1, max_len, fillvalue), fix_length(list2,max_len, fillvalue))]


def sum_many_lists(*lists) -> List[Number]:
    return [sum(x) for x in zip(*lists)]


def substract_lists(list1: Sequence[Number], list2: Sequence[Number], fillvalue: float = 0) -> List[Number]:
    max_len = max(len(list1), len(list2))
    return [x-y for x, y in zip(fix_length(list1, max_len, fillvalue), fix_length(list2, max_len, fillvalue))]


def add_to_total_with_offset(total: List[Number], list_to_add: List[Number], offset: int = 0, fillvalue: float = 0) -> \
        List[Number]:
    list_with_offset = apply_offset(list_to_add, offset, fillvalue)
    return sum_lists(total, list_with_offset, fillvalue=fillvalue)


def apply_offset(lst: List[Number], offset: int = 0, fillvalue: float = 0) -> \
        List[Number]:
    return pad(lst, offset, 0, fillvalue) if offset > 0 else lst[-offset:]


def multiply_list_by_factor(lst: Sequence[float], factor: float) -> List[float]:
    return [i * factor for i in lst]


def apply_growth(prior_pricing: Sequence[float], pricing: Sequence[float], forecast: Sequence[float], period: int) -> \
    List[float]:
    # no growth in first year
    if period == 0:
        return pricing

    # determine growth
    current_period_value = element(forecast, period)
    prior_period_value = element(forecast, period - 1)
    is_percent = prior_period_value != 0
    # apply growth
    if is_percent:
        growth = current_period_value / prior_period_value - 1
        return multiply_list_by_factor(prior_pricing, 1 + growth)
    else:
        flat_growth = current_period_value
        total_pricing = abs(sum(pricing))
        return multiply_list_by_factor(pricing, flat_growth / total_pricing if total_pricing != 0 else 0)


def apply_seasonality(pricing: Sequence[float], allocation: float) -> List[float]:
    return multiply_list_by_factor(pricing, allocation / 100)


apply_qty = multiply_list_by_factor


def cumulative_sum(lst: Sequence[float]) -> List[Number]:
    return list(accumulate(lst))


def round_list(lst: Sequence[float], precision=2) -> List[float]:
    return [round(elem, precision) for elem in lst]


def get_forecast_length(flow: Flow):

    years_to_forecast = useful_len(flow.forecast.quantity)
    residual_months = max(0, useful_len(flow.pricing.cash) - 1, useful_len(flow.pricing.recognition) - 1, useful_len(flow.pricing.invoice) - 1)
    # if flow.type == 'outflow':
        # years_to_forecast = max(years_to_forecast, flow.asset_useful_life)
    return years_to_forecast + ceil(residual_months / 12)


def prune_pricing(flow: Flow, pricing: Sequence[float]):
    # reduce arrays to non-zero values
    trimmed_pricing = pricing[:useful_len(pricing)]
    if flow.type == 'outflow':
        return negate_list(trimmed_pricing)
    return trimmed_pricing


def zero_list(period: str, years_to_forecast: int):
    length = years_to_forecast if period == 'yearly' else years_to_forecast * 4 if period == 'quarterly' else years_to_forecast * 12 if period == 'monthly' else 12
    return [0] * length


def get_offset_to_project(project, flow):
    # determine project to flow date offset
    offset = 0
    if project.start_period and flow.start_period:
        d1 = parse_ymd(project.start_period)
        d2 = parse_ymd(flow.start_period)
        offset = diff_month(d2, d1)
    return offset


def find_create_assembly_tree(category, flow: Flow, total: list):
    entity = find_by_id(category.items, flow.entity_id)
    if entity is None:
        entity = ReportEntity(id=flow.entity_id, title=flow.entity.name if flow.entity else 'Untitled Entity', project_id=flow.project_id, total=total)
        category.items.append(entity)
    else:
        entity.total = sum_lists(entity.total, total)

    assembly = find_by_id(entity.items, flow.assembly_id)
    if assembly is None:
        assembly = ReportAssembly(id=flow.assembly_id, title=flow.assembly.name if flow.assembly else 'Untitled Assembly', entity_id=flow.entity_id, total=total)
        entity.items.append(assembly)
    else:
        assembly.total = sum_lists(assembly.total, total)

    return assembly
