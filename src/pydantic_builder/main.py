"""`pydantic_builders.main` module."""

from abc import ABC, abstractmethod
from typing import Any, Generic, Self, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class AbstractBaseBuilder(ABC, Generic[T]):
    """Base class to create builders for pydantic models subclasses.

    Attributes:

        attributes: dict[str, Any] = {}

    Methods:
        __init__: Initializes the builder with the default instance and the attributes.
        build: Creates an instance of the parameter class.
    """

    attributes: dict[str, Any] = {}

    def __init__(self, attributes: dict[str, Any] | None = None) -> None:
        if attributes is None:
            attributes = {}

        self.attributes = {**self.default_instance.model_dump(), **attributes}

    @property
    @abstractmethod
    def default_instance(self) -> T:
        """Returns the default instance of the parameter class.


        This method must be implemented in the subclass.
        The `default_instance` purpose is to define the default values for the attributes.

        """

        return T()

    def get_parameter_class(self) -> type[T]:
        """Returns the parameter class."""

        # NOTE : Useful link to understand the below <VM, 28/02/2024>
        # https://discuss.python.org/t/runtime-access-to-type-parameters/37517

        return self.__orig_bases__[0].__args__[0]

    def build(self) -> T:
        """Creates instance of the parameter class."""

        cls = self.get_parameter_class()
        return cls(**self.attributes)

    def reset(self) -> Self:
        """Resets the builder to default instance."""

        new_builder = self.__class__()
        self = new_builder
        return self

    def with_attribute(self, key: str, value: Any) -> Self:
        """Sets the attribute of the builder."""

        self.attributes[key] = value
        return self

    def with_(self, **kwars: Any) -> Self:
        """Sets an attribute of the class to be built.

        Args:
        ------------------------------
        **kwargs: Any
            The attribute to be set.
            (Limited to 1 attribute per call)

        """

        return self
