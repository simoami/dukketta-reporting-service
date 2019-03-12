from .base import BaseModel
from src.models.report_entity import ReportEntity
from typing import List


class ReportOutputItem(BaseModel):

    swagger_types = {
        'id': str,
        'title': str,
        'total': List[float],
        'items': List[ReportEntity]
    }

    attribute_map = {
        'id': 'id',
        'title': 'title',
        'total': 'total',
        'items': 'items'
    }

    def __init__(self, id=None, title=None, total=None, raw_total: List[float] = None, items=None):
        """ReportOutputItem - a model defined in Swagger"""

        self._id = None
        self._title = None
        self._total = []
        self._raw_total = []
        self._items = []
        self.discriminator = None

        self.id = id
        if title is not None:
            self.title = title
        if total is not None:
            self.total = total
        if raw_total is not None:
            self.raw_total = raw_total
        if items is not None:
            self.items = items

    @property
    def id(self):
        """Gets the id of this ReportOutputItem.


        :return: The id of this ReportOutputItem.
        :rtype: str
        """
        return self._id

    @id.setter
    def id(self, id):
        """Sets the id of this ReportOutputItem.


        :param id: The id of this ReportOutputItem.
        :type: str
        """
        if id is None:
            raise ValueError("Invalid value for `id`, must not be `None`")

        self._id = id

    @property
    def title(self):
        """Gets the title of this ReportOutputItem.


        :return: The title of this ReportOutputItem.
        :rtype: str
        """
        return self._title

    @title.setter
    def title(self, title):
        """Sets the title of this ReportOutputItem.


        :param title: The title of this ReportOutputItem.
        :type: str
        """

        self._title = title

    @property
    def total(self):
        """Gets the total of this ReportOutputItem.


        :return: The total of this ReportOutputItem.
        :rtype: list[float]
        """
        return self._total

    @total.setter
    def total(self, total):
        """Sets the total of this ReportOutputItem.


        :param total: The total of this ReportOutputItem.
        :type: list[float]
        """

        self._total = total

    @property
    def raw_total(self):
        """Gets the raw total of this ReportOutputItem.


        :return: The raw total of this ReportOutputItem.
        :rtype: list[float]
        """
        return self._raw_total

    @raw_total.setter
    def raw_total(self, raw_total: List[float]):
        """Sets the total of this ReportOutputItem.


        :param raw_total: The raw total of this ReportOutputItem.
        :type: list[float]
        """

        self._raw_total = raw_total

    @property
    def items(self) -> List[ReportEntity]:
        """Gets the items of this ReportOutputItem.


        :return: The items of this ReportOutputItem.
        :rtype: list[ReportFlow]
        """
        return self._items

    @items.setter
    def items(self, items: List[ReportEntity]):
        """Sets the items of this ReportOutputItem.


        :param items: The items of this ReportOutputItem.
        :type: list[ReportFlow]
        """

        self._items = items
