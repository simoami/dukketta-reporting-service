from .base import BaseModel
from typing import List
import datetime
from src.models.report_output_item import ReportOutputItem


class ReportOutput(BaseModel):

    swagger_types = {
        'data': List[ReportOutputItem],
        'data_labels': List[str],
        'date': str,
        'duration': int,
        'name': str
    }

    attribute_map = {
        'data': 'data',
        'data_labels': 'dataLabels',
        'date': 'date',
        'duration': 'duration',
        'name': 'name'
    }

    def __init__(self, data: List[ReportOutputItem]=None, date=None, data_labels=[], duration=0, name=None):  # noqa: E501
        self._data = data
        self._data_labels = data_labels
        self._date = date if date else datetime.datetime.utcnow().replace(microsecond=0).isoformat()
        self._duration = duration
        self._name = name

    @property
    def data(self) -> List[ReportOutputItem]:
        """Gets the report data of this ReportOutput.


        :return: The report data of this ReportOutput.
        :rtype: List[ReportOutputItem]
        """
        return self._data

    @data.setter
    def data(self, data: List[ReportOutputItem]):
        """Sets the report data of this ReportOutput.


        :param data: The report data of this ReportOutput.
        :type data: List[ReportOutputItem]
        """
        self._data = data

    @property
    def data_labels(self) -> List[str]:
        """Gets the report data_labels of this ReportOutput.


        :return: The report data_labels of this ReportOutput.
        :rtype: List[str]
        """
        return self._data_labels

    @data_labels.setter
    def data_labels(self, data_labels: List[str]):
        """Sets the report data_labels of this ReportOutput.


        :param data_labels: The report data_labels of this ReportOutput.
        :type data_labels: List[str]
        """
        self._data_labels = data_labels

    @property
    def date(self) -> str:
        """Gets the report date of this ReportOutput.


        :return: The report date.
        :rtype: str
        """
        return self._date

    @date.setter
    def date(self, date: str):
        """Sets the report date of this ReportOutput.


        :param date: The report date.
        :type date: str
        """
        self._date = date

    @property
    def duration(self) -> int:
        """Gets the report duration of this ReportOutput.


        :return: The report duration.
        :rtype: str
        """
        return self._duration

    @duration.setter
    def duration(self, duration: int):
        """Sets the report duration of this ReportOutput.


        :param duration: The report duration.
        :type duration: int
        """
        self._duration = duration

    @property
    def name(self) -> str:
        """Gets the report name of this ReportOutput.


        :return: The report name.
        :rtype: str
        """
        return self._name

    @name.setter
    def name(self, name: str):
        """Sets the report name of this ReportOutput.


        :param name: The report name.
        :type name: str
        """
        self._name = name

