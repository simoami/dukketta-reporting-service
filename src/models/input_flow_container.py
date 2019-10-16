from .base import BaseModel
from .flow import Flow
from .project import Project


class InputFlowContainer(BaseModel):

    swagger_types = {
        'project': Project,
        'flow': Flow,
        'min_years': int
    }
    attribute_map = {
        'project': 'project',
        'flow': 'flow',
        'min_years': 'minYears'
    }

    def __init__(self, min_years=None, project=None, flow=None):
        self._min_years = None
        self._project = None
        self._flow = None
        if min_years is not None:
            self.min_years = min_years
        if flow is not None:
            self.flow = flow
        if project is not None:
            self.project = project


    @property
    def min_years(self):
        return self._min_years

    @min_years.setter
    def min_years(self, min_years):
        self._min_years = min_years

    @property
    def project(self) -> Project:
        return self._project

    @project.setter
    def project(self, project: Project):
        self._project = project

    @property
    def flow(self) -> Flow:
        return self._flow

    @flow.setter
    def flow(self, flow: Flow):
        self._flow = flow
