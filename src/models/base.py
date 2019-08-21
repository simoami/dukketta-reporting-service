import decimal
import pprint
import six
import typing
import datetime
from typing_inspect import is_generic_type
from collections.abc import Mapping, Iterable
T = typing.TypeVar('T')


class GenericMeta(type): pass

def json(name):
    def decorator(func):
        '''
            Decorator, mark a function as viewable and gather some metadata in the process

        '''

        def call(*pargs, **kwargs):
            return func(*pargs, **kwargs)

        # Mark the function as viewable
        call.json_name = name
        return call
    return decorator


def _deserialize(data, klass):
    """Deserializes dict, list, str into an object.
    :param data: dict, list or str.
    :param klass: class literal, or string of class name.
    :return: object.
    """
    if data is None:
        return None

    if klass in six.integer_types or klass in (int, float, str, bool):
        return _deserialize_primitive(data, klass)
    elif klass == object:
        return _deserialize_object(data)
    elif klass == datetime.date:
        return deserialize_date(data)
    elif klass == datetime.datetime:
        return deserialize_datetime(data)
    elif klass == decimal.Decimal:
        return deserialize_decimal(data)
    elif is_generic_type(klass):
        if isinstance(data, Mapping):
            return _deserialize_dict(data, klass.__args__[0])
        elif isinstance(data, Iterable):
            return _deserialize_list(data, klass.__args__[0])
    else:
        return deserialize_model(data, klass)


def _deserialize_primitive(data, klass):
    """Deserializes to primitive type.
    :param data: data to deserialize.
    :param klass: class literal.
    :return: int, long, float, str, bool.
    :rtype: int | long | float | str | bool
    """
    try:
        value = klass(data)
    except UnicodeEncodeError:
        value = six.u(data)
    except TypeError:
        value = data
    return value


def _deserialize_object(value):
    """Return a original value.
    :return: object.
    """
    return value


def deserialize_date(string):
    """Deserializes string to date.
    :param string: str.
    :type string: str
    :return: date.
    :rtype: date
    """
    try:
        from dateutil.parser import parse
        return parse(string).date()
    except ImportError:
        return string


def deserialize_datetime(string):
    """Deserializes string to datetime.
    The string should be in iso8601 datetime format.
    :param string: str.
    :type string: str
    :return: datetime.
    :rtype: datetime
    """
    try:
        from dateutil.parser import parse
        return parse(string)
    except ImportError:
        return string


def deserialize_decimal(value):
    try:
        return decimal.Decimal(str(value))
    except (ImportError, decimal.InvalidOperation):
        return decimal.Decimal(0)  # value


def deserialize_model(data, klass):
    """Deserializes list or dict to model.
    :param data: dict, list.
    :type data: dict | list
    :param klass: class literal.
    :return: model object.
    """
    instance = klass()

    if not instance.swagger_types:
        return data

    for attr, attr_type in instance.swagger_types.items():
        if data is not None \
                and instance.attribute_map[attr] in data \
                and isinstance(data, (list, dict)):
            value = data[instance.attribute_map[attr]]
            setattr(instance, attr, _deserialize(value, attr_type))

    return instance


def _deserialize_list(data, boxed_type):
    """Deserializes a list and its elements.
    :param data: list to deserialize.
    :type data: list
    :param boxed_type: class literal.
    :return: deserialized list.
    :rtype: list
    """
    return [_deserialize(sub_data, boxed_type)
            for sub_data in data]


def _deserialize_dict(data, boxed_type):
    """Deserializes a dict and its elements.
    :param data: dict to deserialize.
    :type data: dict
    :param boxed_type: class literal.
    :return: deserialized dict.
    :rtype: dict
    """
    return {k: _deserialize(v, boxed_type)
            for k, v in data.items()}


class BaseModel(object):
    """
    Abstract class of model with init function,
    which generically assign object parameters.
    """

    # swaggerTypes: The key is attribute name and the
    # value is attribute type.
    swagger_types = {}

    # attributeMap: The key is attribute name and the
    # value is json key in definition.
    attribute_map = {}

    @classmethod
    def from_dict(cls: typing.Type[T], dikt) -> T:
        """Returns the dict as a model"""
        return deserialize_model(dikt, cls)

    def to_dict(self):
        """Returns the model properties as a dict"""
        result = {}

        for attr, _ in self.swagger_types.items():
            value = getattr(self, attr)
            attr_name = self.attribute_map[attr] if attr in self.attribute_map else attr
            if isinstance(value, list):
                result[attr_name] = list(map(
                    lambda x: x.to_dict() if hasattr(x, "to_dict") else x,
                    value
                ))
            elif isinstance(value, decimal.Decimal):
                result[attr_name] = float(value)
            elif hasattr(value, "to_dict"):
                result[attr_name] = value.to_dict()
            elif isinstance(value, dict):
                result[attr_name] = dict(map(
                    lambda item: (item[0], item[1].to_dict())
                    if hasattr(item[1], "to_dict") else item,
                    value.items()
                ))
            else:
                result[attr_name] = value

        return result

    def to_str(self):
        """Returns the string representation of the model"""
        return pprint.pformat(self.to_dict())

    def __repr__(self):
        """For `print` and `pprint`"""
        return self.to_str()

    def __eq__(self, other):
        """Returns true if both objects are equal"""
        # if not isinstance(other, ReportOutputItem):
        #     return False

        return self.__dict__ == other.__dict__

    def __ne__(self, other):
        """Returns true if both objects are not equal"""
        return not self == other
