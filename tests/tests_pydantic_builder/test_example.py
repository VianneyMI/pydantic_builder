"""Example of usage of `pydantic_builder` package.

This test module demonstrates how to use the `AbstractBaseBuilder` class to create builders for pydantic models.
"""

from pydantic_builder.example import Ingredient, Recipe, Range
from pydantic_builder.main import AbstractBaseBuilder


class RangeBuilder(AbstractBaseBuilder[Range]):
    """Builder for `Range` model."""

    @property
    def default_instance(self) -> Range:
        return Range(min=0, max=5)


class IngredientBuilder(AbstractBaseBuilder[Ingredient]):
    """Builder for `Ingredient` model."""

    @property
    def default_instance(self) -> Ingredient:
        return Ingredient(id=1, name="flour", quantity=100, unit="g")


class RecipeBuilder(AbstractBaseBuilder[Recipe]):
    """Builder for `Recipe` model."""

    @property
    def default_instance(self) -> Recipe:
        return Recipe(
            title="New Recipe",
            serving_size=4,
            preparation_time=30,
            cooking_time=60,
            ingredients=[
                Ingredient(id=1, name="flour", quantity=100, unit="g"),
                Ingredient(id=2, name="sugar", quantity=100, unit="g"),
                Ingredient(id=3, name="salt", quantity=100, unit="g"),
            ],
            steps=[
                "Mix the ingredients",
                "Bake the recipe",
            ],
        )


class TestRangeBuilder:
    def test_main(self) -> None:
        """Should create a range matching the default `Range` instance."""
        range_builder = RangeBuilder()
        range_ = range_builder.build()
        assert range_ == range_builder.default_instance

    def test_size_with_one_bound(self) -> None:
        """Tests the `size` method of the `Range` class with one bound.

        The default instance of `Range` has both bounds, so we have to set one of them to `None` to test the `size` method.
        This shows the usefulness of the builder pattern, as the test is not polluted by the setup.
        We only need to set what we want to test.
        """
        range_ = RangeBuilder().with_(min=None).build()
        assert range_.size() == float("inf")

        range_ = RangeBuilder().with_(max=None).build()
        assert range_.size() == float("inf")

    def test_size_with_min_equals_max(self) -> None:
        """Tests the `size` method of the `Range` class with min equals max.

        We can chain the `.with_` method to set the attributes of the `Range` instance.
        """
        range_ = RangeBuilder().with_(min=1).with_(max=1).build()
        assert range_.size() == 0

    def test_mul(self) -> None:
        """Tests the `__mul__` method of the `Range` class."""
        range_ = RangeBuilder().with_(min=1).with_(max=2).build()
        assert range_ * 2 == Range(min=2, max=4)

    def test_add(self) -> None:
        """Tests the `__add__` and `__radd__` methods of the `Range` class."""
        range_ = RangeBuilder().with_(min=1).with_(max=2).build()
        assert range_ + 2 == Range(min=3, max=4)
        assert 2 + range_ == Range(min=3, max=4)


class TestIngredientBuilder:
    def test_main(self) -> None:
        """Should create an ingredient matching the default `Ingredient` instance."""
        ingredient_builder = IngredientBuilder()
        ingredient = ingredient_builder.build()
        assert ingredient == ingredient_builder.default_instance

    def test_convert_to_grams(self) -> None:
        """Tests the `convert_to_grams` method of the `Ingredient` class."""
        ingredient = (
            IngredientBuilder()
            .with_(
                quantity=1,
            )
            .with_(
                unit="kg",
            )
            .build()
        )
        assert ingredient.quantity == 1
        assert ingredient.unit == "kg"

        converted_ingredient = ingredient.convert_to_grams()
        assert converted_ingredient.quantity == 1000
        assert converted_ingredient.unit == "g"


class TestRecipeBuilder:

    def test_main(self) -> None:
        """Should create a recipe matching the default `Recipe` instance."""
        recipe_builder = RecipeBuilder()
        recipe = recipe_builder.build()
        assert recipe == recipe_builder.default_instance

    def test_scale_recipe(self) -> None:
        """Tests the `scale_recipe` method of the `Recipe` class."""
        recipe = RecipeBuilder().build()
        assert recipe.serving_size == 4
        assert recipe.ingredients[0].quantity == 100

        scaled_recipe = recipe.scale_recipe(8)
        assert scaled_recipe.serving_size == 8
        assert scaled_recipe.ingredients[0].quantity == 200

    def test_get_total_grams_with_float(self) -> None:
        """Tests the `get_total_grams` method of the `Recipe` class with float quantities.
        Shows that we can combine several builders to create a more complex instance.
        """
        recipe = (
            RecipeBuilder()
            .with_(
                ingredients=[
                    IngredientBuilder().with_(quantity=1, unit="g").build(),
                    IngredientBuilder().with_(quantity=1, unit="kg").build(),
                ]
            )
            .build()
        )

        total_grams = recipe.get_total_grams()
        assert isinstance(total_grams, float)
        assert total_grams == 1001

    def test_get_total_grams_with_range(self) -> None:
        """Tests the `get_total_grams` method of the `Recipe` class with range quantities.
        Shows that we can combine several builders to create a more complex instance.
        """
        recipe = (
            RecipeBuilder()
            .with_(
                ingredients=[
                    IngredientBuilder().with_(quantity=1, unit="g").build(),
                    IngredientBuilder().with_(quantity=1, unit="kg").build(),
                    IngredientBuilder()
                    .with_(
                        quantity=RangeBuilder().with_(min=1, max=2).build(),
                        unit="g",
                    )
                    .build(),
                ]
            )
            .build()
        )

        total_grams = recipe.get_total_grams()
        assert isinstance(total_grams, Range)
        assert total_grams == Range(min=1002, max=1003)

    def test_get_total_grams_with_range_less_condensed(self) -> None:
        """Same as previous test, but written in a less condensed way."""

        # Arrange
        range_builder = RangeBuilder()
        ingredient_builder = IngredientBuilder()
        recipe_builder = RecipeBuilder()

        ingredient_1 = ingredient_builder.with_(quantity=1, unit="g").build()
        ingredient_2 = ingredient_builder.with_(quantity=1, unit="kg").build()
        ingredient_3 = ingredient_builder.with_(
            quantity=range_builder.with_(min=1, max=2).build(),
            unit="g",
        ).build()

        ingredients = [
            ingredient_1,
            ingredient_2,
            ingredient_3,
        ]

        recipe = recipe_builder.with_(ingredients=ingredients).build()

        total_grams = recipe.get_total_grams()
        assert isinstance(total_grams, Range)
        assert total_grams == Range(min=1002, max=1003)
