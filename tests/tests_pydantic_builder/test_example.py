from re import I
from pydantic_builder.example import Ingredient, Recipe, Range
from pydantic_builder.main import AbstractBaseBuilder


class RangeBuilder(AbstractBaseBuilder[Range]):
    @property
    def default_instance(self) -> Range:
        return Range(min=0, max=5)


class IngredientBuilder(AbstractBaseBuilder[Ingredient]):
    @property
    def default_instance(self) -> Ingredient:
        return Ingredient(id=1, name="flour", quantity=100, unit="g")


class RecipeBuilder(AbstractBaseBuilder[Recipe]):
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
        range_builder = RangeBuilder()
        range_ = range_builder.build()
        assert range_ == range_builder.default_instance

    def test_size_with_one_bound(self) -> None:
        range_ = RangeBuilder().with_(min=None).build()
        assert range_.size() == float("inf")

        range_ = RangeBuilder().with_(max=None).build()
        assert range_.size() == float("inf")

    def test_size_with_min_equals_max(self) -> None:
        range_ = RangeBuilder().with_(min=1).with_(max=1).build()
        assert range_.size() == 0

    def test_mul(self) -> None:
        range_ = RangeBuilder().with_(min=1).with_(max=2).build()
        assert range_ * 2 == Range(min=2, max=4)

    def test_add(self) -> None:
        range_ = RangeBuilder().with_(min=1).with_(max=2).build()
        assert range_ + 2 == Range(min=3, max=4)
        assert 2 + range_ == Range(min=3, max=4)


class TestIngredientBuilder:
    def test_main(self) -> None:
        ingredient_builder = IngredientBuilder()
        ingredient = ingredient_builder.build()
        assert ingredient == ingredient_builder.default_instance

    def test_convert_to_grams(self) -> None:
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
        recipe_builder = RecipeBuilder()
        recipe = recipe_builder.build()
        assert recipe == recipe_builder.default_instance

    def test_scale_recipe(self) -> None:
        recipe = RecipeBuilder().build()
        assert recipe.serving_size == 4
        assert recipe.ingredients[0].quantity == 100

        scaled_recipe = recipe.scale_recipe(8)
        assert scaled_recipe.serving_size == 8
        assert scaled_recipe.ingredients[0].quantity == 200

    def test_get_total_grams_with_float(self) -> None:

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
