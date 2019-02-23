from .base import BaseModel
from .project import Project
from .flow import Flow
from typing import List


class InputProjectContainer(BaseModel):

    swagger_types = {
        'project': Project,
        'flows': List[Flow],
        'min_years': int
    }
    attribute_map = {
        'project': 'project',
        'flows': 'flows',
        'min_years': 'minYears'
    }

    def __init__(self, min_years=None, project=None, flows=None):
        self._min_years = None
        self._project = None
        self._flows = None
        if min_years is not None:
            self.min_years = min_years
        if project is not None:
            self.project = project
        if flows is not None:
            self.flows = flows

    @property
    def min_years(self):
        return self._min_years

    @min_years.setter
    def min_years(self, min_years):
        self._min_years = min_years

    @property
    def project(self):
        return self._project

    @project.setter
    def project(self, project):
        self._project = project

    @property
    def flows(self):
        return self._flows

    @flows.setter
    def flows(self, flows):
        self._flows = flows
