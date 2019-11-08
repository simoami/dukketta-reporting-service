from decimal import Decimal as D, ROUND_CEILING
from src.utils.common import dollar, decimal_round

import logging
from src.models.amortization_output import AmortizationOutput
from src.models.amortization_schedule import AmortizationSchedule

MONTHS_IN_YEAR = D('12')
UNIT_PRECISION = 4
PERCENT_PRECISION = 5

logger = logging.getLogger('app.services.amortization')


_when_to_num = {'end': 0, 'begin': 1,
                'e': 0, 'b': 1,
                0: 0, 1: 1,
                'beginning': 1,
                'start': 1,
                'finish': 0}


def pmt(rate, nper, pv, fv=0, when='end'):
    """
    Compute the payment against loan principal plus interest.

    Given:
     * a present value, `pv` (e.g., an amount borrowed)
     * a future value, `fv` (e.g., 0)
     * an interest `rate` compounded once per period, of which
       there are
     * `nper` total
     * and (optional) specification of whether payment is made
       at the beginning (`when` = {'begin', 1}) or the end
       (`when` = {'end', 0}) of each period
    Return:
       the (fixed) periodic payment.

    Parameters
    ----------
    rate : Rate of interest (per period)
    nper : Number of compounding periods
    pv : Present value
    fv : optional
        Future value (default = 0)
    when : {{'begin', 1}, {'end', 0}}, {string, int}
        When payments are due ('begin' (1) or 'end' (0))
    Returns
    -------
    out :
        Payment against loan plus interest.  If all input is scalar, returns a scalar float.
    """

    when = _convert_when(when)
    temp = (1 + rate) ** nper
    mask = (rate == 0)
    masked_rate = (1 if mask else rate)
    fact = nper if mask else ((1 + masked_rate * when) * (temp - 1) / masked_rate)
    return -(fv + pv * temp) / fact


def get_effective_rate(rate, payments_per_year, cf):
    if cf == 0:
        cf = payments_per_year
    p1 = 1 + rate / cf
    p2 = D(cf) / payments_per_year
    return D(str(pow(p1, p2) - 1))


def get_periodic_payment(
        effective_rate,
        amount,
        nper,
        when='end'
):
    if nper == 0:
        return 0

    return -pmt(
        effective_rate,
        nper,
        amount,
        0,
        when
      )


def get_adjusted_payments_per_year(payments_per_year, loan_term):
    minimum_payments_per_year = MONTHS_IN_YEAR / loan_term if loan_term > 0 else 0
    return max(minimum_payments_per_year, payments_per_year)


def generate_payment_schedule(
        amount: D,
        loan_term: int,  # in months
        rate: D,
        payments_per_year: D,
        compound_frequency: D,
        extra_payment: D = 0,
        interest_only_period: int = 0,
        final_amount: D =0,
        when='end'
    ) -> AmortizationOutput:

    if amount == 0 or loan_term < 1 or payments_per_year <= 0 or compound_frequency < 0 or float(rate) > 100 or interest_only_period > loan_term:
        return AmortizationOutput(
            period_interest_rate=0,
            monthly_interest_rate=0,
            total_payments=0,
            total_interest=0,
            period_payment=0,
            period_payment_interest_only=0,
            schedule=[]
        )

    rate_value = D(str(rate)) / 100

    interest_only_months = D(str(interest_only_period / payments_per_year)) * MONTHS_IN_YEAR

    # below was commented out because it caused loan terms mostly comprised of interest-only period to bump the payment frequency
    adjusted_payments_per_year = get_adjusted_payments_per_year(payments_per_year, loan_term)
    # adjusted_payments_per_year = payments_per_year

    # nper is the total number of payments for the principal payment period
    nper = decimal_round((loan_term - interest_only_months) / MONTHS_IN_YEAR * adjusted_payments_per_year, round=ROUND_CEILING, precision=0)
    # interest_only_nper is just like nper but for the interest only period
    nper_interest_only = interest_only_period

    # effective interest rates (one for the requested payment frequency and one for monthly)
    effective_rate = get_effective_rate(rate_value, adjusted_payments_per_year, compound_frequency)
    monthly_rate = get_effective_rate(rate_value, MONTHS_IN_YEAR, compound_frequency)

    # periodic_payment represents one single payment installment and includes the principal and interest
    periodic_payment = get_periodic_payment(
        effective_rate,
        amount,
        nper,
        when
    )
    periodic_payment_interest_only = effective_rate * amount

    # Totals
    total_payments_interest_only_period = periodic_payment_interest_only * nper_interest_only
    total_payments_principal_period = periodic_payment * nper
    total_payments = total_payments_principal_period + total_payments_interest_only_period
    total_interest = total_payments - amount if nper > 0 else total_payments

    logger.info('amount: {0:,.2f}\tmonthly rate: {1:.2f}\tperiodic payment with principal and interest: {2:.2f}\ttotal interest: {3:.2f}\ttotal_payments: {4:.2f}'.format(
        amount, monthly_rate, periodic_payment, total_interest, total_payments))

    # rate = Decimal(str(rate)).quantize(Decimal('.000001'))
    return AmortizationOutput(
        period_interest_rate=decimal_round(effective_rate, precision=PERCENT_PRECISION),
        monthly_interest_rate=decimal_round(monthly_rate, precision=PERCENT_PRECISION),
        total_payments=dollar(total_payments),
        total_interest=dollar(total_interest),
        period_payment=periodic_payment,
        period_payment_interest_only=periodic_payment_interest_only,
        schedule=list(_generate_payment_schedule(loan_term, amount, extra_payment, adjusted_payments_per_year, monthly_rate, periodic_payment, interest_only_months))
    )


# Internal Methods

def _convert_when(when):
    try:
        return _when_to_num[when]
    except (KeyError, TypeError):
        return [_when_to_num[x] for x in when]


def _generate_payment_schedule(
        loan_term_months,
        amount,
        extra_payment,
        payments_per_year,
        monthly_rate,
        base_payment,
        interest_only_months: int = 0
):
    interest_accrued = D('0')
    balance = amount
    payment = base_payment + extra_payment  # dollar(payment + extra_payment, round=ROUND_HALF_UP)
    # _loan_paid_indicator = Decimal('0.00')
    # while balance >= _loan_paid_indicator:
    for i in range(1, loan_term_months + 1):
        in_interest_only_months = i <= interest_only_months
        apply_payment = i % (12 / payments_per_year) == 0
        last_period = i == loan_term_months
        interest_raw = balance * monthly_rate
        interest = interest_raw  # dollar(interest_raw, round=ROUND_HALF_UP)
        interest_accrued += interest
        # dollar(monthly_installment - interest_accrued, round=ROUND_HALF_UP) if apply_payment else D('0')
        principal = payment - interest_accrued if apply_payment and not in_interest_only_months else D('0')
        monthly_installment = principal + interest_accrued if apply_payment else D('0')

        balance += interest
        # principal = monthly_installment - interest
        if not in_interest_only_months and (last_period or balance <= principal or (apply_payment and balance <= (principal + interest_accrued))):
            yield AmortizationSchedule(
                monthly_installment=decimal_round(balance, precision=UNIT_PRECISION),
                principal=decimal_round(balance - interest_accrued, precision=UNIT_PRECISION),
                interest=decimal_round(interest, precision=UNIT_PRECISION),
                interest_accrued=decimal_round(interest_accrued, precision=UNIT_PRECISION),
                balance=D('0')
            )
            break

        balance -= principal
        if apply_payment:
            balance -= interest_accrued

        yield AmortizationSchedule(
            monthly_installment=decimal_round(monthly_installment, precision=UNIT_PRECISION),
            principal=decimal_round(principal, precision=UNIT_PRECISION),
            interest=decimal_round(interest, precision=UNIT_PRECISION),
            interest_accrued=decimal_round(interest_accrued, precision=UNIT_PRECISION) if apply_payment else D('0'),
            balance=decimal_round(balance)
        )
        if apply_payment:
            interest_accrued = D('0')
        i += 1


# fv = 0
# pv = 200000
# rate = 0.075 / 12
# nper = 15 * 12
#
# def f(pmt):
#   return fv + pv*(1 + rate)**nper + pmt*(1 + rate*0) / rate*((1 + rate)**nper - 1)


# fv = 0
# pv = 200000
# rate = 0.075 / 12
# nper = 15 * 12
#
# for per in range(nper):
#   principal = -np.ppmt(rate, per, nper, pv)
#   interest = -np.ipmt(rate, per, nper, pv)
#   print(principal, interest, principal + interest)
