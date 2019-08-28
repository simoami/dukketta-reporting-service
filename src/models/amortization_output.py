from decimal import Decimal

from .base import BaseModel
from typing import List
from src.models.amortization_schedule import AmortizationSchedule


class AmortizationOutput(BaseModel):
    swagger_types = {
        'period_interest_rate': Decimal,
        'monthly_interest_rate': Decimal,
        'total_payments': Decimal,
        'total_interest': Decimal,
        'period_payment': Decimal,
        'period_payment_interest_only': Decimal,
        'schedule': List[AmortizationSchedule]
    }

    attribute_map = {
        'period_interest_rate': 'periodInterestRate',
        'monthly_interest_rate': 'monthlyInterestRate',
        'total_payments': 'totalPayments',
        'total_interest': 'totalInterest',
        'period_payment': 'periodPayment',
        'period_payment_interest_only': 'periodPaymentInterestOnly',
        'schedule': 'schedule'
    }

    def __init__(self, period_interest_rate=None, monthly_interest_rate=None, total_payments=None, total_interest=None, period_payment=None, period_payment_interest_only=None, schedule=None):

        self._period_interest_rate = None
        self._monthly_interest_rate = None
        self._total_payments = None
        self._total_interest = None
        self._period_payment = None
        self._period_payment_interest_only = None
        self._schedule = None
        self.discriminator = None
        if period_interest_rate is not None:
            self.period_interest_rate = period_interest_rate
        if monthly_interest_rate is not None:
            self.monthly_interest_rate = monthly_interest_rate
        if total_payments is not None:
            self.total_payments = total_payments
        if total_interest is not None:
            self.total_interest = total_interest
        if period_payment is not None:
            self.period_payment = period_payment
        if period_payment_interest_only is not None:
            self.period_payment_interest_only = period_payment_interest_only
        if schedule is not None:
            self.schedule = schedule

    @property
    def period_interest_rate(self) -> Decimal:
        """Gets the period_interest_rate of this AmortizationOutput.

        :return: The period_interest_rate of this AmortizationOutput.
        :rtype: Decimal
        """
        return self._period_interest_rate

    @period_interest_rate.setter
    def period_interest_rate(self, period_interest_rate: Decimal):
        """Sets the period_interest_rate of this AmortizationOutput.

        :param period_interest_rate: The period_interest_rate of this AmortizationOutput.
        :type: Decimal
        """

        self._period_interest_rate = period_interest_rate

    @property
    def monthly_interest_rate(self) -> Decimal:
        """Gets the monthly_interest_rate of this AmortizationOutput.

        :return: The monthly_interest_rate of this AmortizationOutput.
        :rtype: Decimal
        """
        return self._monthly_interest_rate

    @monthly_interest_rate.setter
    def monthly_interest_rate(self, monthly_interest_rate: Decimal):
        """Sets the monthly_interest_rate of this AmortizationOutput.

        :param monthly_interest_rate: The monthly_interest_rate of this AmortizationOutput.
        :type: Decimal
        """

        self._monthly_interest_rate = monthly_interest_rate

    @property
    def total_payments(self) -> Decimal:
        """Gets the total_payments of this AmortizationOutput.

        :return: The total_payments of this AmortizationOutput.
        :rtype: Decimal
        """
        return self._total_payments

    @total_payments.setter
    def total_payments(self, total_payments: Decimal):
        """Sets the total_payments of this AmortizationOutput.

        :param total_payments: The total_payments of this AmortizationOutput.
        :type: Decimal
        """

        self._total_payments = total_payments

    @property
    def total_interest(self) -> Decimal:
        """Gets the total_interest of this AmortizationOutput.

        :return: The total_interest of this AmortizationOutput.
        :rtype: Decimal
        """
        return self._total_interest

    @total_interest.setter
    def total_interest(self, total_interest: Decimal):
        """Sets the total_interest of this AmortizationOutput.

        :param total_interest: The total_interest of this AmortizationOutput.
        :type: Decimal
        """

        self._total_interest = total_interest

    @property
    def period_payment(self) -> Decimal:
        """Gets the period_payment of this AmortizationOutput.

        :return: The period_payment of this AmortizationOutput.
        :rtype: Decimal
        """
        return self._period_payment

    @period_payment.setter
    def period_payment(self, period_payment: Decimal):
        """Sets the period_payment of this AmortizationOutput.

        :param period_payment: The period_payment of this AmortizationOutput.
        :type: Decimal
        """

        self._period_payment = period_payment

    @property
    def period_payment_interest_only(self) -> Decimal:
        """Gets the period_payment_interest_only of this AmortizationOutput.

        :return: The period_payment_interest_only of this AmortizationOutput.
        :rtype: Decimal
        """
        return self._period_payment_interest_only

    @period_payment_interest_only.setter
    def period_payment_interest_only(self, period_payment_interest_only: Decimal):
        """Sets the period_payment_interest_only of this AmortizationOutput.

        :param period_payment_interest_only: The period_payment_interest_only of this AmortizationOutput.
        :type: Decimal
        """

        self._period_payment_interest_only = period_payment_interest_only

    @property
    def schedule(self) -> AmortizationSchedule:
        """Gets the schedule of this AmortizationOutput.

        :return: The schedule of this AmortizationOutput.
        :rtype: list[InstallmentSchedule]
        """
        return self._schedule

    @schedule.setter
    def schedule(self, schedule: AmortizationSchedule = []):
        """Sets the schedule of this AmortizationOutput.

        :param schedule: The schedule of this AmortizationOutput.
        :type: list[InstallmentSchedule]
        """
        self._schedule = schedule
