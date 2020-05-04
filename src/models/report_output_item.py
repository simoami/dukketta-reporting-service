from .base import BaseModel
from src.models.report_entity import ReportEntity
from typing import List


class ReportOutputItem(BaseModel):

    swagger_types = {
        'id': str,
        'title': str,
        'type': str,
        'total_label': str,
        'total': List[float],
        'items': List,
        'has_line_items': bool,
        'collapsed': bool
    }

    attribute_map = {
        'id': 'id',
        'title': 'title',
        'type': 'type',
        'total_label': 'totalLabel',
        'total': 'total',
        'items': 'items',
        'has_line_items': 'hasLineItems',
        'collapsed': 'collapsed'
    }

    def __init__(self, id=None, title=None, type="item", total_label=None, total=None, raw_total: List[float] = None, items=None, has_line_items=None, collapsed=None):
        """ReportOutputItem - a model defined in Swagger"""

        self._id = None
        self._title = None
        self._type = None
        self._total_label = None
        self._total = []
        self._raw_total = []
        self._items = []
        self._has_line_items = False
        self._collapsed = True

        self.id = id
        if title is not None:
            self.title = title
        if type is not None:
            self.type = type
        if total_label is not None:
            self.total_label = total_label
        if total is not None:
            self.total = total
        if raw_total is not None:
            self.raw_total = raw_total
        if items is not None:
            self.items = items
        if has_line_items is not None:
            self.has_line_items = has_line_items
        if collapsed is not None:
            self.collapsed = collapsed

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
    def type(self):
        return self._type

    @type.setter
    def type(self, type):
        allowed_values = ["category", "section", "item", "total"]
        if type not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(type, allowed_values)
            )

        self._type = type

    @property
    def total_label(self):
        """Gets the total_label of this ReportOutputItem.  # noqa: E501


        :return: The total_label of this ReportOutputItem.  # noqa: E501
        :rtype: str
        """
        return self._total_label

    @total_label.setter
    def total_label(self, total_label):
        """Sets the total_label of this ReportOutputItem.


        :param total_label: The total_label of this ReportOutputItem.  # noqa: E501
        :type: str
        """

        self._total_label = total_label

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

    @property
    def has_line_items(self):
        """Gets the has_line_items prop of this ReportOutputItem.


        :return: The has_line_items prop of this ReportOutputItem.
        :rtype: bool
        """
        return self._has_line_items

    @has_line_items.setter
    def has_line_items(self, has_line_items):
        """Sets the has_line_items prop of this ReportOutputItem.


        :param has_line_items: The has_line_items prop of this ReportOutputItem.
        :type: bool
        """
        if has_line_items is None:
            raise ValueError("Invalid value for `has_line_items`, must not be `None`")

        self._has_line_items = has_line_items

    @property
    def collapsed(self):
        """Gets the collapsed prop of this ReportOutputItem.


        :return: The collapsed prop of this ReportOutputItem.
        :rtype: bool
        """
        return self._collapsed

    @collapsed.setter
    def collapsed(self, collapsed):
        """Sets the collapsed prop of this ReportOutputItem.


        :param collapsed: The collapsed prop of this ReportOutputItem.
        :type: bool
        """
        if collapsed is None:
            raise ValueError("Invalid value for `collapsed`, must not be `None`")

        self._collapsed = collapsed

