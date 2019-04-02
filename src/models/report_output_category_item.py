from typing import Union, List
from .base import BaseModel
from src.models.report_output_item import ReportOutputItem


class ReportOutputCategoryItem(BaseModel):

    swagger_types = {
        'id': str,
        'title': str,
        'type': str,
        'total_label': str,
        'total': List[float],
        'items': List
    }

    attribute_map = {
        'id': 'id',
        'title': 'title',
        'type': 'type',
        'total_label': 'totalLabel',
        'total': 'total',
        'items': 'items'
    }

    def __init__(self, id=None, title=None, type=None, total_label=None, total=None, items=None):  # noqa: E501
        """ReportOutputCategoryItem - a model defined in Swagger"""  # noqa: E501

        self._id = None
        self._title = None
        self._type = None
        self._total_label = None
        self._total = []
        self._items = []
        self.discriminator = None

        self.id = id
        if title is not None:
            self.title = title
        if type is not None:
            self.type = type
        if total_label is not None:
            self.total_label = total_label
        if total is not None:
            self.total = total
        if items is not None:
            self.items = items

    @property
    def id(self):
        """Gets the id of this ReportOutputCategoryItem.  # noqa: E501


        :return: The id of this ReportOutputCategoryItem.  # noqa: E501
        :rtype: str
        """
        return self._id

    @id.setter
    def id(self, id):
        """Sets the id of this ReportOutputCategoryItem.


        :param id: The id of this ReportOutputCategoryItem.  # noqa: E501
        :type: str
        """
        if id is None:
            raise ValueError("Invalid value for `id`, must not be `None`")  # noqa: E501

        self._id = id

    @property
    def title(self):
        """Gets the title of this ReportOutputCategoryItem.  # noqa: E501


        :return: The title of this ReportOutputCategoryItem.  # noqa: E501
        :rtype: str
        """
        return self._title

    @title.setter
    def title(self, title):
        """Sets the title of this ReportOutputCategoryItem.


        :param title: The title of this ReportOutputCategoryItem.  # noqa: E501
        :type: str
        """

        self._title = title

    @property
    def type(self):
        return self._type

    @type.setter
    def type(self, type):
        allowed_values = ["group", "section"]
        if type not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(type, allowed_values)
            )

        self._type = type

    @property
    def total_label(self):
        """Gets the total_label of this ReportOutputCategoryItem.  # noqa: E501


        :return: The total_label of this ReportOutputCategoryItem.  # noqa: E501
        :rtype: str
        """
        return self._total_label

    @total_label.setter
    def total_label(self, total_label):
        """Sets the total_label of this ReportOutputCategoryItem.


        :param total_label: The total_label of this ReportOutputCategoryItem.  # noqa: E501
        :type: str
        """

        self._total_label = total_label

    @property
    def total(self):
        """Gets the total of this ReportOutputCategoryItem.  # noqa: E501


        :return: The total of this ReportOutputCategoryItem.  # noqa: E501
        :rtype: list[float]
        """
        return self._total

    @total.setter
    def total(self, total):
        """Sets the total of this ReportOutputCategoryItem.


        :param total: The total of this ReportOutputCategoryItem.  # noqa: E501
        :type: list[float]
        """

        self._total = total

    @property
    def items(self):
        """Gets the items of this ReportOutputCategoryItem.  # noqa: E501


        :return: The items of this ReportOutputCategoryItem.  # noqa: E501
        :rtype: list[ReportOutputItem]
        """
        return self._items

    @items.setter
    def items(self, items):
        """Sets the items of this ReportOutputCategoryItem.


        :param items: The items of this ReportOutputCategoryItem.  # noqa: E501
        :type: list[ReportOutputItem]
        """

        self._items = items


ReportOutputCategoryItem.swagger_types['items'] = Union[List[ReportOutputItem], List[ReportOutputCategoryItem]]
