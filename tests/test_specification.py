"""Unit tests for Specification domain model."""

from spec_rules.specification import Specification, spec_rule


# Helper functions for tests
def _is_positive(x: int) -> bool:
    return x > 0


def _is_even(x: int) -> bool:
    return x % 2 == 0


def _is_large(x: int) -> bool:
    return abs(x) > 100


def _is_small(x: int) -> bool:
    return x < 10


def test_create_specification():
    """Test creating a basic specification."""
    spec = Specification(name="is_positive", description="Number is positive", func=_is_positive)

    assert spec.name == "is_positive"
    assert spec.description == "Number is positive"
    assert spec(5) is True
    assert spec(-5) is False


def test_specification_callable():
    """Test that specification is callable."""
    is_even = Specification(name="is_even", description="Number is even", func=_is_even)

    assert is_even(4) is True
    assert is_even(3) is False


def test_specification_is_satisfied_by():
    """Test callable evaluation."""
    is_positive = Specification(name="is_positive", description="Number is positive", func=_is_positive)

    assert is_positive(10) is True
    assert is_positive(-10) is False


def test_specification_and_operator():
    """Test AND composition with & operator."""
    is_positive = Specification("positive", "Positive", _is_positive)
    is_even = Specification("even", "Even", _is_even)

    combined = is_positive & is_even

    assert combined(4) is True  # positive and even
    assert combined(3) is False  # positive but not even
    assert combined(-2) is False  # even but not positive
    assert combined.name == "positive_and_even"


def test_specification_or_operator():
    """Test OR composition with | operator."""
    is_positive = Specification("positive", "Positive", _is_positive)
    is_large = Specification("large", "Large", _is_large)

    combined = is_positive | is_large

    assert combined(5) is True  # positive
    assert combined(150) is True  # large and positive
    assert combined(-150) is True  # large (absolute value)
    assert combined(-5) is False  # neither positive nor large
    assert combined.name == "positive_or_large"


def test_specification_not_operator():
    """Test NOT negation with ~ operator."""
    is_even = Specification("even", "Even", _is_even)

    is_odd = ~is_even

    assert is_odd(3) is True
    assert is_odd(4) is False
    assert is_odd.name == "not_even"


def test_specification_complex_composition():
    """Test complex composition with multiple operators."""
    is_positive = Specification("positive", "Positive", _is_positive)
    is_even = Specification("even", "Even", _is_even)
    is_small = Specification("small", "Small", _is_small)

    # (positive AND even) OR small
    complex_spec = (is_positive & is_even) | is_small

    assert complex_spec(4) is True  # positive, even, and small
    assert complex_spec(2) is True  # positive, even, and small
    assert complex_spec(-5) is True  # small (even if negative)
    assert complex_spec(15) is False  # positive but not even and not small


def test_specification_with_plain_function():
    """Test composing specification with plain function."""
    is_positive = Specification("positive", "Positive", _is_positive)

    # Compose with a plain function
    combined = is_positive & _is_even

    assert combined(4) is True
    assert combined(3) is False
    assert combined(-2) is False


def test_specification_operator_chaining():
    """Test chaining multiple operators."""
    is_positive = Specification("positive", "Positive", _is_positive)
    is_even = Specification("even", "Even", _is_even)
    is_small = Specification("small", "Small", _is_small)

    # Chain multiple operators
    combined = is_positive & is_even & is_small

    assert combined(4) is True  # positive, even, and small
    assert combined(2) is True  # positive, even, and small
    assert combined(12) is False  # positive and even but not small
    assert combined(3) is False  # positive and small but not even


def test_specification_dsl():
    """Test DSL pattern with context manager."""
    with Specification.dsl() as spec:
        complex_spec = spec.and_("positive", "Positive", _is_positive).and_("even", "Even", _is_even)

    assert complex_spec(4) is True
    assert complex_spec(3) is False
    assert complex_spec(-2) is False


def test_specification_default_func():
    """Test specification with default function (always True)."""
    spec = Specification()

    assert spec(None) is True
    assert spec(42) is True
    assert spec("anything") is True


def test_decorator_basic():
    """Test basic decorator usage."""

    @spec_rule(name="is_adult", description="Person is 18 or older")
    def check_age(age: int) -> bool:
        return age >= 18

    # Should work as a callable
    assert check_age(25) is True
    assert check_age(16) is False

    # Should be a Specification instance
    assert isinstance(check_age, Specification)
    assert check_age.name == "is_adult"
    assert check_age.description == "Person is 18 or older"


def test_decorator_defaults_to_function_name():
    """Test decorator uses function name and docstring as defaults."""

    @spec_rule()
    def is_positive(x: int) -> bool:
        """Checks if number is positive."""
        return x > 0

    assert is_positive.name == "is_positive"
    assert is_positive.description == "Checks if number is positive."
    assert is_positive(5) is True
    assert is_positive(-3) is False


def test_decorator_composition():
    """Test that decorated functions can be composed."""

    @spec_rule(name="is_positive", description="Positive number")
    def check_positive(x: int) -> bool:
        return x > 0

    @spec_rule(name="is_even", description="Even number")
    def check_even(x: int) -> bool:
        return x % 2 == 0

    # Compose with &
    positive_and_even = check_positive & check_even
    assert positive_and_even(4) is True
    assert positive_and_even(3) is False
    assert positive_and_even(-2) is False

    # Compose with |
    positive_or_even = check_positive | check_even
    assert positive_or_even(3) is True
    assert positive_or_even(-2) is True
    assert positive_or_even(-3) is False

    # Compose with ~
    not_positive = ~check_positive
    assert not_positive(-1) is True
    assert not_positive(1) is False


def test_decorator_with_regular_specification():
    """Test composing decorated function with regular Specification."""

    @spec_rule(name="is_adult", description="Adult")
    def check_age(age: int) -> bool:
        return age >= 18

    is_positive = Specification("positive", "Positive", _is_positive)

    # Should compose seamlessly
    combined = check_age & is_positive
    assert combined(25) is True
    assert combined(16) is False
    assert combined(-5) is False


def test_decorator_uses_custom_metadata():
    """Test that decorator uses custom name and description."""

    @spec_rule(name="custom_name", description="Custom description")
    def my_function(x: int) -> bool:
        """Original docstring."""
        return x > 0

    # Should use the custom name and description
    assert my_function.name == "custom_name"
    assert my_function.description == "Custom description"
    assert my_function(5) is True
    assert my_function(-3) is False
