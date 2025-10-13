"""Tests for `pydantic_builder.main` module."""

from pydantic import BaseModel

from pydantic_builder.main import AbstractBaseBuilder


class Point(BaseModel):
    """Dummy class for testing representing a point."""

    x: int
    y: int


class PointBuilder(AbstractBaseBuilder[Point]):
    """Builder for `Point` model."""

    @property
    def default_instance(self) -> Point:
        """Returns the default instance of `Point`."""

        return Point(x=0, y=0)


class TestPointBuilder:
    def test_build(self) -> None:
        """Should create a point matching the default `Point` instance.

        By default, the `.build()` method should return the default instance of targeted class
        as defined in the `default_instance` property.
        """

        point_builder = PointBuilder()
        point = point_builder.build()
        assert point == Point(x=0, y=0)

    def test_with_(self) -> None:
        """Should override the `x` attribute in the default `Point` instance.

        By using the `.with_` method, we can override the attributes of the default instance.
        """

        point_builder = PointBuilder()
        point = point_builder.with_(x=10).build()
        assert point == Point(x=10, y=0)

    def test_get_parameter_class(self) -> None:
        """Should return the `Point` class.

        The target class, i.e the class that is being built, can be retrieved using the
        `get_parameter_class` method.
        """

        point_builder = PointBuilder()
        assert point_builder.get_parameter_class() is Point
