from .base import BaseModel


class Project(BaseModel):

    swagger_types = {
        'id': str,
        'name': str,
        'start_period': str,
        'fiscal_start_month': int
    }

    attribute_map = {
        'id': 'id',
        'name': 'name',
        'start_period': 'startPeriod',
        'fiscal_start_month': 'fiscalStartMonth'
    }

    def __init__(self, id=None, name=None, start_period=None, fiscal_start_month=None):

        self._id = None
        self._name = None
        self._start_period = None
        self._fiscal_start_month = 1

        if id is not None:
            self.id = id
        if name is not None:
            self.name = name
        if start_period is not None:
            self.start_period = start_period
        if fiscal_start_month is not None:
            self.fiscal_start_month = fiscal_start_month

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
    def start_period(self) -> str:
        return self._start_period

    @start_period.setter
    def start_period(self, start_period: str):
        self._start_period = start_period

    @property
    def fiscal_start_month(self) -> int:
        return self._fiscal_start_month

    @fiscal_start_month.setter
    def fiscal_start_month(self, fiscal_start_month: int):
        self._fiscal_start_month = fiscal_start_month

