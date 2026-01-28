"""Test that specifications are picklable."""

import pickle

import pytest

from spec_rules.specification import Specification


# Module-level functions for pickle testing (local functions can't be pickled)
def _check_positive(x: int) -> bool:
    """Check if number is positive."""
    return x > 0


def _check_even(x: int) -> bool:
    """Check if number is even."""
    return x % 2 == 0


# Create specifications from named functions
check_positive = Specification("is_positive", "Positive number", _check_positive)
check_even = Specification("is_even", "Even number", _check_even)


def test_pickle_decorated_specification():
    """Test that decorated specifications can be pickled."""
    # Pickle and unpickle
    pickled = pickle.dumps(check_positive)
    unpickled = pickle.loads(pickled)

    # Should work the same
    assert unpickled(5) is True
    assert unpickled(-3) is False
    assert unpickled.name == "is_positive"
    assert unpickled.description == "Positive number"


def test_pickle_composed_specification():
    """Test that composed specifications can be pickled."""
    # Compose
    positive_and_even = check_positive & check_even

    # Pickle and unpickle
    pickled = pickle.dumps(positive_and_even)
    unpickled = pickle.loads(pickled)

    # Should work the same
    assert unpickled(4) is True
    assert unpickled(3) is False
    assert unpickled(-2) is False


def test_pickle_negated_specification():
    """Test that negated specifications can be pickled."""
    # Negate
    not_positive = ~check_positive

    # Pickle and unpickle
    pickled = pickle.dumps(not_positive)
    unpickled = pickle.loads(pickled)

    # Should work the same
    assert unpickled(-1) is True
    assert unpickled(1) is False


def test_lambda_not_picklable():
    """Test that lambda functions raise ValueError."""
    with pytest.raises(ValueError, match="Lambda functions are not allowed"):
        Specification("test", "Test", lambda x: True)
