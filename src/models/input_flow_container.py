from .base import BaseModel
from .flow import Flow


class InputFlowContainer(BaseModel):

    swagger_types = {
        'flow': Flow,
        'min_years': int
    }
    attribute_map = {
        'flow': 'flow',
        'min_years': 'minYears'
    }

    def __init__(self, min_years=None, flow=None):
        self._min_years = None
        self._flow = None
        if min_years is not None:
            self.min_years = min_years
        if flow is not None:
            self.flow = flow

    @property
    def min_years(self):
        return self._min_years

    @min_years.setter
    def min_years(self, min_years):
        self._min_years = min_years

    @property
    def flow(self):
        return self._flow

    @flow.setter
    def flow(self, flow):
        self._flow = flow
