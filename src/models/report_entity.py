from .base import BaseModel
from typing import List
from src.models.report_assembly import ReportAssembly


class ReportEntity(BaseModel):

    swagger_types = {
        'id': str,
        'title': str,
        'type': str,
        'project_id': str,
        'items': List[ReportAssembly],
        'total': List[float]
    }

    attribute_map = {
        'id': 'id',
        'title': 'title',
        'type': 'type',
        'project_id': 'projectId',
        'items': 'items',
        'total': 'total'
    }

    def __init__(self, id=None, title=None, project_id=None, items=None, total=None):
        """ReportFlow - a model defined in Swagger"""

        self._id = None
        self._title = None
        self.type = 'entity'
        self._project_id = None
        self._items = []
        self._total = []

        if id is not None:
            self.id = id
        if title is not None:
            self.title = title
        if project_id is not None:
            self.project_id = project_id
        if items is not None:
            self.items = items
        if total is not None:
            self.total = total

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
    def title(self):
        """Gets the title of this ReportFlow.


        :return: The title of this ReportFlow.
        :rtype: str
        """
        return self._title

    @title.setter
    def title(self, title):
        """Sets the title of this ReportFlow.


        :param title: The title of this ReportFlow.
        :type: str
        """
        self._title = title

    @property
    def project_id(self):
        return self._project_id

    @project_id.setter
    def project_id(self, project_id):
        self._project_id = project_id

    @property
    def items(self) -> List[ReportAssembly]:
        """Gets the items of this ReportEntity.  # noqa: E501


        :return: The items of this ReportEntity.  # noqa: E501
        :rtype: list[ReportOutputItem]
        """
        return self._items

    @items.setter
    def items(self, items: List[ReportAssembly]):
        """Sets the items of this ReportEntity.


        :param items: The items of this ReportEntity.  # noqa: E501
        :type: list[ReportOutputItem]
        """
        self._items = items

    @property
    def total(self):
        """Gets the total of this ReportFlow.


        :return: The total of this ReportFlow.
        :rtype: list[float]
        """
        return self._total

    @total.setter
    def total(self, total):
        """Sets the total of this ReportFlow.


        :param total: The total of this ReportFlow.
        :type: list[float]
        """

        self._total = total

