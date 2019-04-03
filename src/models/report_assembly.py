from .base import BaseModel
from typing import List
from src.models.report_flow import ReportFlow


class ReportAssembly(BaseModel):

    swagger_types = {
        'id': str,
        'title': str,
        'type': str,
        'entity_id': str,
        'flows': List[ReportFlow],
        'total': List[float]
    }

    attribute_map = {
        'id': 'id',
        'title': 'title',
        'type': 'type',
        'entity_id': 'entityId',
        'flows': 'flows',
        'total': 'total'
    }

    def __init__(self, id=None, title=None, entity_id=None, flows=None, total=None):
        """ReportFlow - a model defined in Swagger"""

        self._id = None
        self._title = None
        self._entity_id = None
        self._flows = []
        self._total = []

        self.type = 'assembly'
        if id is not None:
            self.id = id
        if title is not None:
            self.title = title
        if entity_id is not None:
            self.entity_id = entity_id
        if flows is not None:
            self.flows = flows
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
    def entity_id(self):
        return self._entity_id

    @entity_id.setter
    def entity_id(self, entity_id):
        self._entity_id = entity_id

    @property
    def flows(self) -> List[ReportFlow]:
        """Gets the flows of this ReportAssembly.  # noqa: E501


        :return: The flows of this ReportAssembly.  # noqa: E501
        :rtype: list[ReportOutputItem]
        """
        return self._flows

    @flows.setter
    def flows(self, flows: List[ReportFlow]):
        """Sets the flows of this ReportAssembly.


        :param flows: The flows of this ReportAssembly.  # noqa: E501
        :type: list[ReportOutputItem]
        """
        self._flows = flows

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

