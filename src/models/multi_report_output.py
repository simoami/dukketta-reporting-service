from .base import BaseModel
from src.models.report_output import ReportOutput


class MultiReportOutput(BaseModel):

    swagger_types = {
        'profit_loss': ReportOutput,
        'cash_flow': ReportOutput,
        'balance_sheet': str,
    }

    attribute_map = {
        'profit_loss': 'profitLoss',
        'cash_flow': 'cashFlow',
        'balance_sheet': 'balanceSheet',
    }

    def __init__(self, profit_loss: ReportOutput = None, cash_flow: ReportOutput = None, balance_sheet: ReportOutput = None, ):  # noqa: E501
        self._profit_loss = profit_loss
        self._cash_flow = cash_flow
        self._balance_sheet = balance_sheet

    @property
    def profit_loss(self) -> ReportOutput:
        """Gets the income report.


        :return: The report data.
        :rtype: ReportOutput
        """
        return self._profit_loss

    @profit_loss.setter
    def profit_loss(self, profit_loss: ReportOutput):
        """Sets the income report.


        :param profit_loss: The report data.
        :type profit_loss: ReportOutput
        """
        self._profit_loss = profit_loss

    @property
    def cash_flow(self) -> ReportOutput:
        """Gets the cash flow report.


        :return: The report data.
        :rtype: ReportOutput
        """
        return self._cash_flow

    @cash_flow.setter
    def cash_flow(self, cash_flow: ReportOutput):
        """Sets the cash flow report.


        :param cash_flow: The report data.
        :type cash_flow: ReportOutput
        """
        self._cash_flow = cash_flow

    @property
    def balance_sheet(self) -> ReportOutput:
        """Gets the income report.


        :return: The report data.
        :rtype: ReportOutput
        """
        return self._balance_sheet

    @balance_sheet.setter
    def balance_sheet(self, balance_sheet: ReportOutput):
        """Sets the income report.


        :param balance_sheet: The report data.
        :type balance_sheet: ReportOutput
        """
        self._balance_sheet = balance_sheet
