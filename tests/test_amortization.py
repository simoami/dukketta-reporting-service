import unittest
from src.services import amortization
from src.utils.common import decimal_round
from decimal import Decimal as D


class TestAmortization(unittest.TestCase):

    def test_generate_monthly_payment_schedule(self):
        payments_per_year = 12
        compound_frequency = 12
        loan_term = 12
        amort = amortization.generate_payment_schedule(
            1000,
            loan_term=loan_term,
            rate=6,
            payments_per_year=payments_per_year,
            compound_frequency=compound_frequency
        )
        schedule = amort.schedule
        self.assertEqual(D('1032.80'), amort.total_payments)
        self.assertEqual(D('32.80'), amort.total_interest)
        self.assertEqual(loan_term, len(schedule))
        self.assertEqual(amort.total_payments, decimal_round(sum([x.monthly_installment for x in schedule])))

    def test_generate_quarterly_payment_schedule(self):
        payments_per_year = 4
        compound_frequency = 12
        loan_term = 12
        amort = amortization.generate_payment_schedule(
            1000,
            loan_term=loan_term,
            rate=6,
            payments_per_year=payments_per_year,
            compound_frequency=compound_frequency
        )
        schedule = amort.schedule
        self.assertEqual(D('1037.97'), amort.total_payments)
        self.assertEqual(D('37.97'), amort.total_interest)
        self.assertEqual(loan_term, len(schedule))
        self.assertEqual(amort.total_payments, decimal_round(sum([x.monthly_installment for x in schedule])))

    def test_generate_no_interest_monthly_schedule(self):
        payments_per_year = 12
        compound_frequency = 12
        loan_term = 12
        amort = amortization.generate_payment_schedule(
            1000,
            loan_term=loan_term,
            rate=0,
            payments_per_year=payments_per_year,
            compound_frequency=compound_frequency
        )
        schedule = amort.schedule
        self.assertEqual(D('1000'), amort.total_payments)
        self.assertEqual(D('0'), amort.total_interest)
        self.assertEqual(12, len(schedule))
        self.assertEqual(amort.total_payments, decimal_round(sum([x.monthly_installment for x in schedule])))

    def test_generate_uneven_payment_schedule(self):
        payments_per_year = 1
        compound_frequency = 12
        loan_term = 6
        amort = amortization.generate_payment_schedule(
            1000,
            loan_term=loan_term,
            rate=6,
            payments_per_year=payments_per_year,
            compound_frequency=compound_frequency
        )
        schedule = amort.schedule
        # print(amort)
        # for installment in schedule:
        #     print(installment)
        self.assertEqual(D('1030.38'), amort.total_payments)
        self.assertEqual(D('30.38'), amort.total_interest)
        self.assertEqual(loan_term, len(schedule))
        self.assertEqual(amort.total_payments, decimal_round(sum([x.monthly_installment for x in schedule])))

    def test_generate_payment_schedule_with_interest_only_cycle(self):
        payments_per_year = 12
        compound_frequency = 12
        loan_term = 2 * 12
        interest_only_period = 1 * 12
        amort = amortization.generate_payment_schedule(
            1000,
            loan_term=loan_term,
            rate=6,
            payments_per_year=payments_per_year,
            compound_frequency=compound_frequency,
            interest_only_period=interest_only_period
        )
        schedule = amort.schedule
        # print(amort)
        # for installment in schedule:
        #     print(installment)
        self.assertEqual(D('1092.80'), amort.total_payments)
        self.assertEqual(D('92.80'), amort.total_interest)
        self.assertEqual(loan_term, len(schedule))
        self.assertEqual(amort.total_payments, decimal_round(sum([x.monthly_installment for x in schedule])))

    def test_simple_vs_compounding_loan(self):
        payments_per_year = 1
        compound_frequency = 0
        loan_term = 12
        interest_only_period = 0
        # simple loan
        amort = amortization.generate_payment_schedule(
            10000,
            loan_term=loan_term,
            rate=10,
            payments_per_year=payments_per_year,
            compound_frequency=compound_frequency,
            interest_only_period=interest_only_period
        )
        self.assertEqual(D('11000.00'), amort.total_payments)
        # compounding loan
        compound_frequency = 12
        amort = amortization.generate_payment_schedule(
            10000,
            loan_term=loan_term,
            rate=10,
            payments_per_year=payments_per_year,
            compound_frequency=compound_frequency,
            interest_only_period=interest_only_period
        )
        self.assertEqual(D('11047.14'), amort.total_payments)



if __name__ == '__main__':
    import timeit
    print(timeit.timeit("main()", setup="import unittest", number=100))
    # unittest.main()
