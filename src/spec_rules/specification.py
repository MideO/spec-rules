"""Domain model for Specifications - Core business logic."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager


class Specification[T]:
    """
    Specification Pattern implementation - composable, type-safe business rules.

    A Specification is a callable predicate that can be composed with other specifications
    using logical operators (&, |, ~) to build complex business rules.

    Generic over T - the type of candidate being evaluated.

    Basic Usage:
        >>> # Create a simple specification using decorator (recommended)
        >>> @spec_rule(name="is_positive", description="Number is positive")
        ... def check_positive(x: int) -> bool:
        ...     return x > 0
        >>>
        >>> # Evaluate candidates
        >>> check_positive(5)   # True
        >>> check_positive(-3)  # False
        >>>
        >>> # Or create with a named function
        >>> def is_even_func(x: int) -> bool:
        ...     return x % 2 == 0
        >>> is_even = Specification("is_even", "Even number", is_even_func)

    Composition with Operators:
        >>> @spec_rule(name="is_even", description="Even number")
        ... def check_even(x: int) -> bool:
        ...     return x % 2 == 0
        >>>
        >>> @spec_rule(name="is_small", description="Less than 10")
        ... def check_small(x: int) -> bool:
        ...     return x < 10
        >>>
        >>> # AND composition
        >>> positive_and_even = check_positive & check_even
        >>> positive_and_even(4)   # True
        >>> positive_and_even(3)   # False
        >>>
        >>> # OR composition
        >>> positive_or_small = check_positive | check_small
        >>> positive_or_small(-5)  # True (small)
        >>> positive_or_small(15)  # True (positive)
        >>>
        >>> # NOT composition
        >>> not_positive = ~check_positive
        >>> not_positive(-1)  # True
        >>> not_positive(1)   # False
        >>>
        >>> # Complex composition
        >>> complex_spec = (check_positive & check_even) | check_small
        >>> complex_spec(4)   # True (positive and even)
        >>> complex_spec(-2)  # True (small)
        >>> complex_spec(3)   # True (small)
        >>> complex_spec(15)  # False

    DSL Pattern:
        >>> # Fluent API for building specifications
        >>> def is_adult_func(person): return person['age'] >= 18
        >>> def has_license_func(person): return person.get('has_license', False)
        >>>
        >>> with Specification.dsl() as spec:
        ...     age_check = spec.and_(
        ...         name="is_adult",
        ...         description="Age >= 18",
        ...         func=is_adult_func
        ...     ).and_(
        ...         name="has_license",
        ...         description="Has driver's license",
        ...         func=has_license_func
        ...     )
        >>>
        >>> person = {'age': 25, 'has_license': True}
        >>> age_check(person)  # True

    Using the Decorator (Recommended):
        >>> @spec_rule(name="is_adult", description="Person is 18 or older")
        ... def check_age(age: int) -> bool:
        ...     return age >= 18
        >>>
        >>> check_age(25)  # True - works like a normal function
        >>> check_age(16)  # False
        >>>
        >>> # But it's also a Specification!
        >>> @spec_rule(name="positive", description="Positive")
        ... def check_positive_num(x: int) -> bool:
        ...     return x > 0
        >>>
        >>> combined = check_age & check_positive_num
        >>> combined(20)  # True

    Persistence (Picklable):
        >>> from src.adapters.memory_repository import InMemorySpecificationRepository
        >>> import pickle
        >>>
        >>> # Specifications are picklable (no lambdas!)
        >>> pickled = pickle.dumps(check_positive)
        >>> unpickled = pickle.loads(pickled)
        >>> unpickled(5)  # True
        >>>
        >>> # Store specifications in repository
        >>> repo = InMemorySpecificationRepository()
        >>> repo.save("positive_spec", check_positive)
        >>>
        >>> # Retrieve and use
        >>> retrieved = repo.get("positive_spec")
        >>> retrieved(10)  # True

    Important Notes:
        - Lambda functions are NOT allowed (they're not picklable)
        - Use the @spec_rule decorator or named functions instead
        - All composed specifications are automatically picklable
    """

    def __init__(
        self, name: str | None = None, description: str | None = None, func: Callable[[T], bool] | None = None
    ) -> None:
        """
        Initialize a Specification.

        Args:
            name: Name of the specification
            description: Description of what the specification checks
            func: A named function (not lambda) that evaluates candidates.
                  Must be picklable (no lambdas allowed).

        Raises:
            ValueError: If func is a lambda function (not picklable)
        """
        self.name = name
        self.description = description

        # Default function if none provided
        if func is None:
            func = self._default_true

        # Validate that func is not a lambda (for picklability)
        if func.__name__ == "<lambda>":
            raise ValueError(
                "Lambda functions are not allowed in Specification. "
                "Use the @spec_rule decorator or define a named function instead. "
                "Example: @spec_rule(name='my_spec', description='...') "
                "def my_func(x): return x > 0"
            )

        self.func = func

        # Optional attributes for composed specifications (used by pickle)
        self._left: Specification[T] | Callable[[T], bool] | None = None
        self._right: Specification[T] | Callable[[T], bool] | None = None
        self._inner: Specification[T] | None = None
        self._op: str | None = None

    @staticmethod
    def _default_true(candidate: T) -> bool:
        """Default function that always returns True."""
        return True

    @staticmethod
    @contextmanager
    def dsl[U]() -> Iterator[_SpecificationDSL[U]]:
        """Context manager for fluent DSL specification building."""
        yield _SpecificationDSL(Specification())

    def __call__(self, candidate: T) -> bool:
        """
        Evaluate whether the candidate satisfies this specification.

        Args:
            candidate: The value to evaluate against this specification

        Returns:
            True if the candidate satisfies the specification, False otherwise

        Example:
            >>> @spec_rule(name="positive", description="Positive number")
            ... def is_positive(x: int) -> bool:
            ...     return x > 0
            >>> is_positive(5)   # True
            >>> is_positive(-3)  # False
        """
        return self.func(candidate)

    def __and__(self, other: Callable[[T], bool] | Specification[T]) -> Specification[T]:
        """Operator overload for & - combines with AND logic."""
        op = "and"

        # Create a named wrapper function for picklability
        def and_wrapper(candidate: T) -> bool:
            return self(candidate) and other(candidate)

        # Store references for pickle
        composed = Specification(
            name=self._merge_name(other, op), description=self._merge_description(other, op), func=and_wrapper
        )
        composed._left = self
        composed._right = other
        composed._op = "and"
        return composed

    def __or__(self, other: Callable[[T], bool] | Specification[T]) -> Specification[T]:
        """Operator overload for | - combines with OR logic."""
        op = "or"

        # Create a named wrapper function for picklability
        def or_wrapper(candidate: T) -> bool:
            return self(candidate) or other(candidate)

        # Store references for pickle
        composed = Specification(
            name=self._merge_name(other, op), description=self._merge_description(other, op), func=or_wrapper
        )
        composed._left = self
        composed._right = other
        composed._op = "or"
        return composed

    def __invert__(self) -> Specification[T]:
        """Operator overload for ~ - negates the specification."""

        # Create a named wrapper function for picklability
        def not_wrapper(candidate: T) -> bool:
            return not self(candidate)

        # Store reference for pickle
        composed = Specification(
            name=f"not_{self.name}" if self.name else "not",
            description=f"not ({self.description})" if self.description else "not",
            func=not_wrapper,
        )
        composed._inner = self
        composed._op = "not"
        return composed

    def _merge_name(self, other: Callable[[T], bool], op: str) -> str | None:
        """Merge names when composing specifications."""
        other_name = other.name if isinstance(other, Specification) else getattr(other, "__name__", "lambda")

        if self.name:
            return f"{self.name}_{op}_{other_name}"
        return other_name

    def _merge_description(self, other: Callable[[T], bool], op: str) -> str | None:
        """Merge descriptions when composing specifications."""
        other_desc = other.description if isinstance(other, Specification) else getattr(other, "__doc__", None)

        if self.description:
            return f"{self.description} {op} {other_desc}"
        return other_desc

    def __reduce__(self) -> tuple[Callable[..., Specification[T]], tuple[object, ...]]:
        """Support for pickling - return reconstruction instructions."""
        # Check if this is a composed specification
        if hasattr(self, "_op") and self._op is not None:
            if self._op == "and":
                # Reconstruct using & operator
                return (_reconstruct_and, (self._left, self._right))
            elif self._op == "or":
                # Reconstruct using | operator
                return (_reconstruct_or, (self._left, self._right))
            elif self._op == "not":
                # Reconstruct using ~ operator
                return (_reconstruct_not, (self._inner,))

        # Regular specification - reconstruct from name, description, func
        return (_reconstruct_from_func, (self.name, self.description, self.func))


def spec_rule[T](
    name: str | None = None, description: str | None = None
) -> Callable[[Callable[[T], bool]], Specification[T]]:
    """
    Decorator to convert any function into a Specification.

    Args:
        name: Optional name for the specification (defaults to function name)
        description: Optional description (defaults to function docstring)

    Returns:
        A decorator that wraps the function as a Specification

    Example:
        >>> @spec_rule(name="is_adult", description="Person is 18 or older")
        ... def check_age(age: int) -> bool:
        ...     return age >= 18
        >>>
        >>> check_age(25)  # True
        >>> check_age(16)  # False
        >>>
        >>> # Compose with other specifications
        >>> is_positive = Specification("positive", "Positive number", lambda x: x > 0)
        >>> combined = check_age & is_positive  # Works!
    """

    def decorator(func: Callable[[T], bool]) -> Specification[T]:
        spec_name = name if name is not None else func.__name__
        spec_description = description if description is not None else func.__doc__

        return Specification(name=spec_name, description=spec_description, func=func)

    return decorator


# Reconstruction functions for pickle support (must be module-level)
def _reconstruct_and[T](left: Specification[T], right: Specification[T]) -> Specification[T]:
    """Reconstruct an AND composition."""
    return left & right


def _reconstruct_or[T](left: Specification[T], right: Specification[T]) -> Specification[T]:
    """Reconstruct an OR composition."""
    return left | right


def _reconstruct_not[T](inner: Specification[T]) -> Specification[T]:
    """Reconstruct a NOT composition."""
    return ~inner


def _reconstruct_from_func[T](name: str | None, description: str | None, func: Callable[[T], bool]) -> Specification[T]:
    """Reconstruct a specification from a function."""
    return Specification(name=name, description=description, func=func)


class _SpecificationDSL[T]:
    """DSL wrapper for fluent specification building."""

    def __init__(self, specification: Specification[T]):
        self.specification = specification
        self.name = specification.name
        self.description = specification.description

    def __call__(self, candidate: T) -> bool:
        """Make DSL callable."""
        return self.specification(candidate)

    def and_(self, name: str, description: str, func: Callable[[T], bool]) -> _SpecificationDSL[T]:
        """DSL method for AND composition."""
        # Create a Specification from the func and compose with &
        new_spec = Specification(name=name, description=description, func=func)
        composed = self.specification & new_spec
        return _SpecificationDSL(composed)

    def or_(self, name: str, description: str, func: Callable[[T], bool]) -> _SpecificationDSL[T]:
        """DSL method for OR composition."""
        # Create a Specification from the func and compose with |
        new_spec = Specification(name=name, description=description, func=func)
        composed = self.specification | new_spec
        return _SpecificationDSL(composed)

    def not_(self) -> _SpecificationDSL[T]:
        """DSL method for negation."""
        return _SpecificationDSL(~self.specification)
