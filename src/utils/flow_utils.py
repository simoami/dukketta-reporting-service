from itertools import accumulate
from typing import Sequence, Iterable, List, Union
from math import ceil

from dateutil.relativedelta import relativedelta

from src.utils.common import element, find_by_id
from src.models import Flow, ReportEntity, ReportGroup, InputProjectContainer, InputFlowContainer
from src.utils.common import parse_ymd, get_period_label

Number = Union[float, int]


def aggregate_to_yearly(monthly: Sequence[float], offset: int = 0) -> List[float]:
    """
    Aggregate the input array into a yearly array
    :param monthly: The input array with monthly values
    :param offset: The month offset from january the start date of the supplied monthly list is.
    e.g. if first value is for month of Nov, then pass -2 or 10 as offset to get aggregate of nov, dec,
    then aggregate of next year (12 values)...etc
    :return: The output array with yearly values
    """
    # yearly = []
    # while len(monthly) > 0:
    #     year, monthly = sum(monthly[:12]), monthly[12:]
    #     yearly.append(year)
    # return yearly
    return [sum(monthly[max(i, 0):12+i]) for i in range(-((12+offset)%12), len(monthly), 12)]


def aggregate_to_quarterly(monthly: Sequence[float], offset: int = 0) -> List[float]:
    """
    Aggregate the input array into a quarterly array
    :param monthly: The input array with monthly values
    :param offset: The month offset from january the start date of the supplied monthly list is.
    e.g. if first value is for month of Nov, then pass -2 or 10 as offset to get aggregate of nov, dec,
    then aggregate of next quarter (3 values)...etc
    :return: The output array with quarterly values
    """
    # quarterly = []
    # while len(monthly) > 0:
    #     quarter, monthly = sum(monthly[:4]), monthly[4:]
    #     quarterly.append(quarter)
    # return quarterly
    return [sum(monthly[max(i, 0):3+i]) for i in range(-((3+offset)%3), len(monthly), 3)]


def bs_snapshot(monthly: Sequence[float], period: str, offset: int = 0):
    """
    Returns a list of period snapshots, that is the last element for each period.
    :param monthly: The input array with monthly values
    :param period: the snapshot period. either yearly, quarterly or monthly
    :param offset: The month offset from january the start date of the supplied monthly list is.
    :return:
    """
    snapshot_period = ((11 - offset) % 12, 12) if period == 'yearly' \
        else ((2 - offset) % 3, 3) if period == 'quarterly' \
        else (0, 1)
    return monthly[snapshot_period[0]::snapshot_period[1]]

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
        growth_factor = current_period_value / prior_period_value
        return multiply_list_by_factor(prior_pricing, growth_factor)
    else:
        # calculate growth as a ratio to the first forecast period. Gn = FYn / FY1
        first_period_value = element(forecast, 0)
        growth_factor = current_period_value / first_period_value if first_period_value != 0 else 0
        return multiply_list_by_factor(pricing, growth_factor)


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
    if flow.type == 'loan':
        residual_months = max(residual_months, flow.loan_data.loan_term - 1)
    # if flow.type == 'outflow':
        # years_to_forecast = max(years_to_forecast, flow.asset_useful_life)
    return years_to_forecast + ceil(residual_months / 12)

def get_period_count(flow_container: InputFlowContainer):
    return  get_forecast_length(flow_container.flow)


def prune_pricing(flow: Flow, pricing: Sequence[float]):
    # reduce arrays to non-zero values
    trimmed_pricing = pricing[:useful_len(pricing)]
    if flow.type == 'outflow':
        return negate_list(trimmed_pricing)
    return trimmed_pricing


def zero_list(period: str, years_to_forecast: int):
    length = years_to_forecast if period == 'yearly' else years_to_forecast * 4 if period == 'quarterly' else years_to_forecast * 12 if period == 'monthly' else 12
    return [0] * length


def find_create_group_tree(category, flow: Flow, total: list):
    entity = find_by_id(category.items, flow.group.entity.id)
    if entity is None:
        entity = ReportEntity(id=flow.group.entity.id, title=flow.group.entity.name if flow.group.entity else 'Untitled Entity', project_id=flow.group.entity.project_id, total=total)
        category.items.append(entity)
    else:
        entity.total = sum_lists(entity.total, total)

    group = find_by_id(entity.items, flow.group_id)
    if group is None:
        group = ReportGroup(id=flow.group_id, title=flow.group.name if flow.group else 'Untitled Group', entity_id=flow.group.entity.id, total=total)
        entity.items.append(group)
    else:
        group.total = sum_lists(group.total, total)

    return group


def get_flow_total(flow: Flow, pricing: Sequence[float], years_to_forecast: int):
        """
        Apply forecasting on a given unit using the unit growth factor and quantity growth over time

        """
        trimmed_forecast_price = flow.forecast.price[:useful_len(flow.forecast.price)]
        # add [0] after trimming list of non-zeros for residual of last year
        trimmed_forecast_quantity = flow.forecast.quantity[:useful_len(flow.forecast.quantity)]
        # loop through  useful growth array
        prior_pricing_with_growth = [0] * years_to_forecast * 12
        total = [*prior_pricing_with_growth]

        for year in range(years_to_forecast):

            # apply growth
            pricing_with_growth = apply_growth(prior_pricing_with_growth, pricing, trimmed_forecast_price, year)
            prior_pricing_with_growth = pricing_with_growth
            qty = element(trimmed_forecast_quantity, year)

            for month in range(12):

                # apply seasonality
                offset = year * 12 + month
                allocation = get_allocation(flow.seasonality, offset)
                total_length = len(total)
                month_qty = qty * allocation / 100
                line_total = [(total[offset + ind] if (ind + offset) < total_length else 0) + month_pricing * month_qty for ind, month_pricing in enumerate(pricing_with_growth)]
                total = total[:offset] + line_total
        return total


def get_flow_report_labels(flow_container: InputFlowContainer, period: str, size: int):

    flow = flow_container.flow
    project = flow_container.project

    flow_offset = flow.start_offset or 0
    fiscal_offset = project.fiscal_start_month - 1 if project is not None else 0
    start_date = (parse_ymd(project.start_period) + relativedelta(months=flow_offset)) if project else None

    return [get_period_label(start_date, period=period, period_index=i, fiscal_start_month=fiscal_offset + 1) for
                   i in range(0, size)]


def get_project_report_labels(project_container: InputProjectContainer, period: str, size: int):

    project = project_container.project

    fiscal_offset = project.fiscal_start_month - 1 if project is not None else 0
    start_date = (parse_ymd(project.start_period)) if project else None

    return [get_period_label(start_date, period=period, period_index=i, fiscal_start_month=fiscal_offset + 1) for
                   i in range(0, size)]

