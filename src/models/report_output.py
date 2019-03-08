from .base import BaseModel
from typing import List, Union
from src.models.report_output_category_item import ReportOutputCategoryItem, ReportOutputItem

ReportEntry = Union[ReportOutputCategoryItem, ReportOutputItem]


class ReportOutput(BaseModel):

    swagger_types = {
        'report': List[ReportEntry]
    }

    attribute_map = {
        'report': 'report'
    }

    def __init__(self, report: List[ReportOutputCategoryItem]=None):  # noqa: E501
        self._report = report
        """ReportOutput - a model defined in Swagger"""  # noqa: E501
        self.discriminator = None

    @property
    def report(self) -> List[ReportOutputCategoryItem]:
        """Gets the report of this ReportOutput.


        :return: The report of this ReportOutput.
        :rtype: List[ReportOutputCategoryItem]
        """
        return self._report

    @report.setter
    def report(self, report: List[ReportOutputCategoryItem]):
        """Sets the report of this ReportOutput.


        :param report: The report of this ReportOutput.
        :type report: List[ReportOutputCategoryItem]
        """
        self._report = report

