from decimal import Decimal
from .base import BaseModel


class LoanData(BaseModel):

    swagger_types = {
        'loan_type': str,
        'loan_amount': Decimal,
        'loan_term': int,
        'interest_rate': Decimal,
        'payments_per_year': Decimal,
        'compound_frequency': Decimal,
        'extra_payment': Decimal,
        'final_amount': Decimal,
        'interest_only_period': int,
        'process_as_funding': bool
    }
    attribute_map = {
        'loan_type': 'loanType',
        'loan_amount': 'loanAmount',
        'loan_term': 'loanTerm',
        'interest_rate': 'interestRate',
        'payments_per_year': 'paymentsPerYear',
        'compound_frequency': 'compoundFrequency',
        'extra_payment': 'extraPayment',
        'final_amount': 'finalAmount',
        'interest_only_period': 'interestOnlyPeriod',
        'process_as_funding': 'processAsFunding'
    }

    def __init__(self, loan_type=None, loan_amount=None, loan_term=None, interest_rate=None, payments_per_year=None,
                 compound_frequency=None, extra_payment=None, final_amount=None, interest_only_period=None, process_as_funding=None):

        self._loan_type = None
        self._loan_amount = Decimal('0')
        self._loan_term = None
        self._interest_rate = Decimal('0')
        self._payments_per_year = None
        self._compound_frequency = None
        self._extra_payment = None
        self._final_amount = Decimal('0')
        self._interest_only_period = Decimal('0')
        self._process_as_funding = False

        if loan_type is not None:
            self.loan_type = loan_type
        if loan_amount is not None:
            self.loan_amount = loan_amount
        if loan_term is not None:
            self.loan_term = loan_term
        if interest_rate is not None:
            self.interest_rate = interest_rate
        if payments_per_year is not None:
            self.payments_per_year = payments_per_year
        if compound_frequency is not None:
            self.compound_frequency = compound_frequency
        if extra_payment is not None:
            self.extra_payment = extra_payment
        if final_amount is not None:
            self.final_amount = final_amount
        if interest_only_period is not None:
            self.interest_only_period = interest_only_period
        if process_as_funding is not None:
            self.process_as_funding = process_as_funding

    @property
    def loan_type(self):
        return self._loan_type

    @loan_type.setter
    def loan_type(self, loan_type):
        self._loan_type = loan_type

    @property
    def loan_amount(self):
        return self._loan_amount

    @loan_amount.setter
    def loan_amount(self, loan_amount):
        self._loan_amount = loan_amount

    @property
    def loan_term(self):
        return self._loan_term

    @loan_term.setter
    def loan_term(self, loan_term):
        self._loan_term = loan_term

    @property
    def interest_rate(self):
        return self._interest_rate

    @interest_rate.setter
    def interest_rate(self, interest_rate):
        self._interest_rate = interest_rate

    @property
    def payments_per_year(self):
        return self._payments_per_year

    @payments_per_year.setter
    def payments_per_year(self, payments_per_year):
        self._payments_per_year = payments_per_year

    @property
    def compound_frequency(self):
        return self._compound_frequency

    @compound_frequency.setter
    def compound_frequency(self, compound_frequency):
        self._compound_frequency = compound_frequency

    @property
    def extra_payment(self):
        return self._extra_payment

    @extra_payment.setter
    def extra_payment(self, extra_payment):
        self._extra_payment = extra_payment

    @property
    def final_amount(self):
        return self._final_amount

    @final_amount.setter
    def final_amount(self, final_amount):
        self._final_amount = final_amount

    @property
    def interest_only_period(self) -> int:
        return self._interest_only_period

    @interest_only_period.setter
    def interest_only_period(self, interest_only_period: int):
        self._interest_only_period = interest_only_period

    @property
    def process_as_funding(self) -> bool:
        return self._process_as_funding

    @process_as_funding.setter
    def process_as_funding(self, process_as_funding: bool):
        self._process_as_funding = process_as_funding
