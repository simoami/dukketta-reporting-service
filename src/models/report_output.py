from .base import BaseModel
from typing import List, Union
import datetime
from src.models.report_output_category_item import ReportOutputCategoryItem, ReportOutputItem

ReportEntry = Union[ReportOutputCategoryItem, ReportOutputItem]


class ReportOutput(BaseModel):

    swagger_types = {
        'report': List[ReportEntry],
        'report_date': str,
        'report_duration': int
    }

    attribute_map = {
        'report': 'report',
        'report_date': 'reportDate',
        'report_duration': 'reportDuration'
    }

    def __init__(self, report: List[ReportOutputCategoryItem]=None, report_date=None, report_duration=0):  # noqa: E501
        self._report = report
        self._report_date = report_date if report_date else datetime.datetime.utcnow().replace(microsecond=0).isoformat()

        self._report_duration = report_duration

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

    @property
    def report_date(self) -> str:
        """Gets the report date of this ReportOutput.


        :return: The report date.
        :rtype: str
        """
        return self._report_date

    @report_date.setter
    def report_date(self, report_date: str):
        """Sets the report date of this ReportOutput.


        :param report_date: The report date.
        :type report_date: str
        """
        self._report_date = report_date

    @property
    def report_duration(self) -> int:
        """Gets the report duration of this ReportOutput.


        :return: The report duration.
        :rtype: str
        """
        return self._report_duration

    @report_duration.setter
    def report_duration(self, report_duration: int):
        """Sets the report duration of this ReportOutput.


        :param report_duration: The report duration.
        :type report_duration: int
        """
        self._report_duration = report_duration

