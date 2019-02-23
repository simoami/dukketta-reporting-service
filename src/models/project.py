from .base import BaseModel


class Project(BaseModel):

    swagger_types = {
        'id': str,
        'name': str,
        'start_period': str
    }

    attribute_map = {
        'id': 'id',
        'name': 'name',
        'start_period': 'startPeriod'
    }

    def __init__(self, id=None, name=None, start_period=None):

        self._id = None
        self._name = None
        self._start_period = None

        if id is not None:
            self.id = id
        if name is not None:
            self.name = name
        if start_period is not None:
            self.start_period = start_period

    @property
    def id(self):
        """Gets the id of this ReportFlow.


        :return: The id of this ReportFlow.
        :rtype: str
        """
        return self._id

    @id.setter
    def id(self, id):
        """Sets the id of this ReportFlow.


        :param id: The id of this ReportFlow.
        :type: str
        """

        self._id = id

    @property
    def name(self):
        """Gets the name of this ReportFlow.


        :return: The name of this ReportFlow.
        :rtype: str
        """
        return self._name

    @name.setter
    def name(self, name):
        """Sets the name of this ReportFlow.


        :param name: The name of this ReportFlow.
        :type: str
        """

        self._name = name

    @property
    def start_period(self):
        return self._start_period

    @start_period.setter
    def start_period(self, start_period):
        self._start_period = start_period

