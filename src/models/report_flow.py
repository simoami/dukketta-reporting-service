from .base import BaseModel
from typing import List


class ReportFlow(BaseModel):

    swagger_types = {
        'id': str,
        'name': str,
        'type': str,
        'project_id': str,
        'entity_id': str,
        'assembly_id': str,
        'total': List[float]
    }

    attribute_map = {
        'id': 'id',
        'name': 'name',
        'type': 'type',
        'project_id': 'projectId',
        'entity_id': 'entityId',
        'assembly_id': 'assemblyId',
        'total': 'total'
    }

    def __init__(self, id=None, name=None, type=None, project_id=None, entity_id=None, assembly_id=None, total=None):
        """ReportFlow - a model defined in Swagger"""

        self._id = None
        self._name = None
        self._type = None
        self._project_id = None
        self._entity_id = None
        self._assembly_id = None
        self._total = []
        self.discriminator = None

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
    def type(self):
        """Gets the type of this ReportFlow.


        :return: The type of this ReportFlow.
        :rtype: str
        """
        return self._type

    @type.setter
    def type(self, type):
        """Sets the type of this ReportFlow.


        :param type: The type of this ReportFlow.
        :type: str
        """
        allowed_values = ["inflow", "outflow", "loan"]
        if type not in allowed_values:
            raise ValueError(
                "Invalid value for `type` ({0}), must be one of {1}"
                .format(type, allowed_values)
            )

        self._type = type

    @property
    def project_id(self):
        return self._project_id

    @project_id.setter
    def project_id(self, project_id):
        self._project_id = project_id

    @property
    def entity_id(self):
        return self._entity_id

    @entity_id.setter
    def entity_id(self, entity_id):
        self._entity_id = entity_id

    @property
    def assembly_id(self):
        return self._assembly_id

    @assembly_id.setter
    def assembly_id(self, assembly_id):
        self._assembly_id = assembly_id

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

