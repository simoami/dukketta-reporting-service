from typing import List

from .base import BaseModel
from .entity import Entity
from .assembly import Assembly
from .loan_data import LoanData


class FlowPricing(BaseModel):

    swagger_types = {
        'cash': List[float],
        'recognition': List[float],
        'invoice': List[float]
    }
    attribute_map = {
        'cash': 'cash',
        'recognition': 'recognition',
        'invoice': 'invoice'
    }
    # cash: List[float]
    # recognition: List[float]
    # invoice: List[float]

    def __init__(self, cash=None, recognition=None, invoice=None):
        self._cash = []
        self._recognition = []
        self._invoice = []

        if cash is not None:
            self.cash = cash
        if recognition is not None:
            self.recognition = recognition
        if invoice is not None:
            self.invoice = invoice

    @property
    def cash(self) -> str:
        return self._cash

    @cash.setter
    def cash(self, cash: str):
        self._cash = cash

    @property
    def recognition(self) -> str:
        return self._recognition

    @recognition.setter
    def recognition(self, recognition: str):
        self._recognition = recognition

    @property
    def invoice(self) -> str:
        return self._invoice

    @invoice.setter
    def invoice(self, invoice: str):
        self._invoice = invoice






class FlowForecast(BaseModel):

    swagger_types = {
        'price': List[float],
        'quantity': List[float],
    }
    attribute_map = {
        'price': 'price',
        'quantity': 'quantity'
    }
    # price: List[float]
    # quantity: List[float]


class Flow(BaseModel):

    swagger_types = {
        'id': str,
        'name': str,
        'type': str,
        'project_id': str,
        'entity_id': str,
        'assembly_id': str,
        'start_period': int,
        'asset_useful_life': int,
        'balance_sheet': str,
        'balance_sheet_subcategory': str,
        'profit_loss': str,
        'profit_loss_subcategory': str,
        'cash_flow': str,
        'pricing': FlowPricing,
        'forecast': FlowForecast,
        'seasonality': List[float],
        'entity': Entity,
        'assembly': Assembly,
        'loan_data': LoanData
    }

    attribute_map = {
        'id': 'id',
        'name': 'name',
        'type': 'type',
        'project_id': 'projectId',
        'entity_id': 'entityId',
        'assembly_id': 'assemblyId',
        'start_period': 'startPeriod',
        'asset_useful_life': 'assetUsefulLife',
        'balance_sheet': 'balanceSheet',
        'balance_sheet_subcategory': 'balanceSheetSubcategory',
        'profit_loss': 'profitLoss',
        'profit_loss_subcategory': 'profitLossSubcategory',
        'cash_flow': 'cashFlow',
        'pricing': 'pricing',
        'forecast': 'forecast',
        'seasonality': 'seasonality',
        'entity': 'entity',
        'assembly': 'assembly',
        'loan_data': 'loanData'
    }

    # _id: str
    # _name: str
    # _type: str
    # _asset_useful_life: int
    # _balance_sheet: str
    # _balance_sheet_subcategory: str
    # _profit_loss: str
    # _profit_loss_subcategory: str
    # _cash_flow: str
    # _pricing: FlowPricing
    # _forecast: FlowForecast
    # _seasonality: List[float]

    def __init__(self, id=None, name=None, type=None, project_id=None, entity_id=None, assembly_id=None, start_period=None, asset_useful_life=None, pricing=None, forecast=None, seasonality=None, balance_sheet=None,
                 balance_sheet_subcategory=None, profit_loss=None, profit_loss_subcategory=None, cash_flow=None, entity=None, assembly=None, loan_data=None):

        self._id = None
        self._name = None
        self._type = None
        self._project_id = None
        self._entity_id = None
        self._assembly_id = None
        self._start_period = None
        self._asset_useful_life = None
        self._balance_sheet = None
        self._balance_sheet_subcategory = None
        self._profit_loss = None
        self._profit_loss_subcategory = None
        self._cash_flow = None

        self._pricing = FlowPricing()
        self._forecast = FlowForecast()
        self._seasonality = []

        self._entity = None
        self._assembly = None
        self._loan_data = None

        if id is not None:
            self.id = id
        if name is not None:
            self.name = name
        if type is not None:
            self.type = type
        if project_id is not None:
            self.project_id = project_id
        if entity_id is not None:
            self.entity_id = entity_id
        if assembly_id is not None:
            self.assembly_id = assembly_id
        if start_period is not None:
            self.start_period = start_period
        if asset_useful_life is not None:
            self.asset_useful_life = asset_useful_life
        if profit_loss is not None:
            self.profit_loss = profit_loss
        if profit_loss_subcategory is not None:
            self.profit_loss_subcategory = profit_loss_subcategory
        if balance_sheet is not None:
            self.balance_sheet = balance_sheet
        if balance_sheet_subcategory is not None:
            self.balance_sheet_subcategory = balance_sheet_subcategory
        if cash_flow is not None:
            self.cash_flow = cash_flow
        if pricing is not None:
            self.pricing = pricing
        if forecast is not None:
            self.forecast = forecast
        if seasonality is not None:
            self.seasonality = seasonality
        if entity is not None:
            self.entity = entity
        if assembly is not None:
            self.assembly = assembly
        if loan_data is not None:
            self._loan_data = loan_data

    @property
    def id(self) -> str:
        """Gets the id of this ReportFlow.

        :return: The id of this ReportFlow.
        :rtype: str
        """
        return self._id

    @id.setter
    def id(self, id: str):
        """Sets the id of this ReportFlow.

        :param id: The id of this ReportFlow.
        :type: str
        """

        self._id = id

    @property
    def name(self) -> str:
        """Gets the name of this ReportFlow.

        :return: The name of this ReportFlow.
        :rtype: str
        """
        return self._name

    @name.setter
    def name(self, name: str):
        """Sets the name of this ReportFlow.


        :param name: The name of this ReportFlow.
        :type: str
        """

        self._name = name

    @property
    def type(self) -> str:
        return self._type

    @type.setter
    def type(self, type: str):
        allowed_values = ["inflow", "outflow", "loan"]
        if type not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(type, allowed_values)
            )

        self._type = type

    @property
    def project_id(self) -> str:
        return self._project_id

    @project_id.setter
    def project_id(self, project_id: str):
        self._project_id = project_id

    @property
    def entity_id(self) -> str:
        return self._entity_id

    @entity_id.setter
    def entity_id(self, entity_id: str):
        self._entity_id = entity_id

    @property
    def assembly_id(self) -> str:
        return self._assembly_id

    @assembly_id.setter
    def assembly_id(self, assembly_id: str):
        self._assembly_id = assembly_id

    @property
    def start_period(self) -> int:
        return self._start_period

    @start_period.setter
    def start_period(self, start_period: int):
        self._start_period = start_period

    @property
    def asset_useful_life(self):
        return self._asset_useful_life

    @asset_useful_life.setter
    def asset_useful_life(self, asset_useful_life):
        self._asset_useful_life = asset_useful_life

    @property
    def balance_sheet(self) -> str:
        return self._balance_sheet

    @balance_sheet.setter
    def balance_sheet(self, balance_sheet: str):
        allowed_values = ['assets', 'liabilities', 'equity']
        if balance_sheet not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(balance_sheet, allowed_values)
            )

        self._balance_sheet = balance_sheet

    @property
    def balance_sheet_subcategory(self) -> str:
        return self._balance_sheet_subcategory

    @balance_sheet_subcategory.setter
    def balance_sheet_subcategory(self, balance_sheet_subcategory: str):
        allowed_values = [None, '', 'cash', 'receivables', 'prepaid-expenses', 'accrued-income',
                          'inventory', 'securities', 'other-assets', 'accrued-expenses',
                          'payables', 'unearned-income', 'debt', 'other-liabilities', 'retained-earnings',
                          'other-equity', 'funding']
        if balance_sheet_subcategory not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(balance_sheet_subcategory, allowed_values)
            )

        self._balance_sheet_subcategory = balance_sheet_subcategory

    @property
    def profit_loss(self) -> str:
        return self._profit_loss

    @profit_loss.setter
    def profit_loss(self, profit_loss: str):
        allowed_values = ['direct', 'indirect', 'taxes', 'dividends', 'none']
        if profit_loss not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(profit_loss, allowed_values)
            )

        self._profit_loss = profit_loss

    @property
    def profit_loss_subcategory(self) -> str:
        return self._profit_loss_subcategory

    @profit_loss_subcategory.setter
    def profit_loss_subcategory(self, profit_loss_subcategory: str):
        allowed_values = [None, '', 'revenue', 'cogs', 'sga', 'unusual-income', 'unusual-expense', 'other-income',
                          'other-expense', 'interest-income', 'interest-expense', 'taxes-operating', 'taxes-financing',
                          'taxes-investing', 'dividends', 'depreciation'
                          ]
        if profit_loss_subcategory not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(profit_loss_subcategory, allowed_values)
            )

        self._profit_loss_subcategory = profit_loss_subcategory

    @property
    def cash_flow(self) -> str:
        return self._cash_flow

    @cash_flow.setter
    def cash_flow(self, cash_flow: str):
        allowed_values = ['operating', 'investing', 'financing']
        if cash_flow not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(cash_flow, allowed_values)
            )

        self._cash_flow = cash_flow

    @property
    def pricing(self) -> FlowPricing:
        return self._pricing

    @pricing.setter
    def pricing(self, pricing: FlowPricing):
        self._pricing = pricing

    @property
    def forecast(self) -> FlowForecast:
        return self._forecast

    @forecast.setter
    def forecast(self, forecast: FlowForecast):
        self._forecast = forecast

    @property
    def seasonality(self):
        return self._seasonality

    @seasonality.setter
    def seasonality(self, seasonality):
        self._seasonality = seasonality

    @property
    def entity(self):
        return self._entity

    @entity.setter
    def entity(self, entity):
        self._entity = entity

    @property
    def assembly(self):
        return self._assembly

    @assembly.setter
    def assembly(self, assembly):
        self._assembly = assembly

    @property
    def loan_data(self) -> LoanData:
        return self._loan_data

    @loan_data.setter
    def loan_data(self, loan_data: LoanData):
        self._loan_data = loan_data

