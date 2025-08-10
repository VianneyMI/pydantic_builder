"""Tests for `pydantic_builder.main` module."""

from pydantic import BaseModel

from pydantic_builder.main import AbstractBaseBuilder


class Point(BaseModel):
    """Model class for Point."""

    x: int
    y: int


class PointBuilder(AbstractBaseBuilder[Point]):
    """Builder class for `Point` model."""

    @property
    def default_instance(self) -> Point:
        """Returns the default instance of the parameter class."""

        return Point(x=0, y=0)


def test_build() -> None:
    """Tests `kztesting.builders.BaseBuilder.build` function."""

    point_builder = PointBuilder()
    point = point_builder.build()
    assert point == Point(x=0, y=0)


def test_with_attribute() -> None:
    """Tests `kztesting.builders.BaseBuilder.with_attribute` function."""

    point_builder = PointBuilder()
    point = point_builder.with_attribute("x", 10).build()
    assert point == Point(x=10, y=0)


def test_reset() -> None:
    """Tests `kztesting.builders.BaseBuilder.reset` function."""

    point_builder = PointBuilder()
    point = point_builder.with_attribute("x", 10).build()
    assert point == Point(x=10, y=0)

    point = point_builder.reset().build()
    assert point == Point(x=0, y=0)


def main() -> None:
    """Runs all tests in this module."""

    test_build()
    test_with_attribute()
    test_reset()
    print("All tests passed!")


if __name__ == "__main__":
    main()
