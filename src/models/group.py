from .base import BaseModel
from .entity import Entity


class Group(BaseModel):

    swagger_types = {
        'id': str,
        'name': str,
        'start_period': int,
        'sort_order': int,
        'entity': Entity
    }

    attribute_map = {
        'id': 'id',
        'name': 'name',
        'start_period': 'startPeriod',
        'sort_order': 'sortOrder',
        'entity': 'entity'
    }

    def __init__(self, id=None, name=None, start_period=None, sort_order=None, entity=None):

        self._id = None
        self._name = None
        self._start_period = None
        self._sort_order = None
        self._entity = None

        if id is not None:
            self.id = id
        if name is not None:
            self.name = name
        if start_period is not None:
            self.start_period = start_period
        if sort_order is not None:
            self.sort_order = sort_order
        if entity is not None:
            self.entity = entity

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

    @property
    def sort_order(self):
        return self._sort_order

    @sort_order.setter
    def sort_order(self, sort_order):
        self._sort_order = sort_order

    @property
    def entity(self):
        return self._entity

    @entity.setter
    def entity(self, entity):
        self._entity = entity
