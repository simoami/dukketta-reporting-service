from .base import BaseModel


class Assembly(BaseModel):

    swagger_types = {
        'id': str,
        'name': str,
        'start_offset': int,
        'sort_order': int
    }

    attribute_map = {
        'id': 'id',
        'name': 'name',
        'start_offset': 'startPeriod',
        'sort_order': 'sortOrder'
    }

    def __init__(self, id=None, name=None, start_offset=None, sort_order=None):

        self._id = None
        self._name = None
        self._start_offset = None
        self._sort_order = None

        if id is not None:
            self.id = id
        if name is not None:
            self.name = name
        if start_offset is not None:
            self.start_offset = start_offset
        if sort_order is not None:
            self.sort_order = sort_order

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
    def start_offset(self):
        return self._start_offset

    @start_offset.setter
    def start_offset(self, start_offset):
        self._start_offset = start_offset

    @property
    def sort_order(self):
        return self._sort_order

    @sort_order.setter
    def sort_order(self, sort_order):
        self._sort_order = sort_order
