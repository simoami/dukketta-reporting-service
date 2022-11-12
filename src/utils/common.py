from distutils.util import strtobool
from datetime import datetime
from functools import reduce
from hashlib import md5
import decimal
from dateutil.relativedelta import relativedelta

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


def nget(dictionary, keys, default=None):
    """
    get the value of a nested key from a dictionary
    :param dictionary:
    :param keys:
    :param default:
    :return:

        person = {'person':{'name':{'first':'John'}}}
        print (deep_get(person, "person.name.first"))
        # John
        print (deep_get(person, "person.name.lastname"))
        # None
        print (deep_get(person, "person.name.lastname", default="No lastname"))
        # No lastname
    """
    return reduce(lambda d, key: d.get(key, default) if isinstance(d, dict) else default, keys.split("."), dictionary)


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


def get_fiscal_quarter(date: datetime.date, fiscal_start_month: int = 1):
    qs = [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4]
    quarter_ranges = [0, 3, 6, 9]
    fiscal_quarter = qs[(date.month + 12 - fiscal_start_month) % 12]
    first_month = (quarter_ranges[fiscal_quarter - 1] + fiscal_start_month + 11) % 12
    last_month = (first_month + 2) % 12
    return {
        'quarter': fiscal_quarter,
        'first_month': first_month,
        'last_month': last_month
    }


def get_fiscal_year(date: datetime.date, fiscal_start_month: int = 1):
    is_fiscal = fiscal_start_month > 1
    fiscal_date = datetime(date.year, fiscal_start_month, 1)
    return date.year + (0 if not is_fiscal or date < fiscal_date else 1)


def get_period_label(project_start_date: datetime.date, period='yearly', period_index: int = 0, fiscal_start_month: int = 1):
    if project_start_date is None:
        # set to january 1st of current year
        project_start_date = datetime.utcnow().replace(microsecond=0)
        project_start_date = datetime(project_start_date.year, 1, 1)

    is_fiscal = fiscal_start_month > 1
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    if period == 'monthly' or period.isdigit():
        years = max(0, int(period) - 1) if period.isdigit() else 0
        date = project_start_date + relativedelta(months=period_index, years=years)
        fiscal_year = get_fiscal_year(date, fiscal_start_month)
        if is_fiscal:
            return '%s %d FY' % (months[date.month - 1], fiscal_year)
        return '%s %d' % (months[date.month - 1], fiscal_year)

    elif period == 'quarterly':
        date = project_start_date + relativedelta(months=period_index * 3)
        fiscal_year = get_fiscal_year(date, fiscal_start_month)
        fiscal_quarter = get_fiscal_quarter(date, fiscal_start_month)
        # return `${months[fiscalQuarter.firstMonth]}-${months[fiscalQuarter.lastMonth]} ${fiscalYear}`
        if is_fiscal:
            return 'Q%d %d FY' % (fiscal_quarter['quarter'], fiscal_year)
        return 'Q%d %d' % (fiscal_quarter['quarter'], fiscal_year)

    else:
        date = project_start_date + relativedelta(years=period_index)
        fiscal_year = get_fiscal_year(date, fiscal_start_month)
        if is_fiscal:
            return 'FY%d' % fiscal_year
        return '%d' % fiscal_year
    
def get_period_dates(project_start_date: datetime.date, period='yearly', period_index: int = 0, fiscal_start_month: int = 1):
    if project_start_date is None:
        # set to january 1st of current year
        project_start_date = datetime.utcnow().replace(microsecond=0)
        project_start_date = datetime(project_start_date.year, 1, 1)

    is_fiscal = fiscal_start_month > 1
    if period == 'monthly' or period.isdigit():
        years = max(0, int(period) - 1) if period.isdigit() else 0
        date = project_start_date + relativedelta(months=period_index, years=years)
        fiscal_year = get_fiscal_year(date, fiscal_start_month)
        return (date, date.replace(year=fiscal_year)  + relativedelta(day=31), fiscal_year)

    elif period == 'quarterly':
        date = project_start_date + relativedelta(months=period_index * 3)
        fiscal_year = get_fiscal_year(date, fiscal_start_month)
        fiscal_quarter = get_fiscal_quarter(date, fiscal_start_month)
        # return `${months[fiscalQuarter.firstMonth]}-${months[fiscalQuarter.lastMonth]} ${fiscalYear}`
        return (fiscal_quarter['quarter'], fiscal_year)

    else:
        date = project_start_date + relativedelta(years=period_index)
        fiscal_year = get_fiscal_year(date, fiscal_start_month)
        return '%d' % fiscal_year