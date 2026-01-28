"""Test the hexagonal architecture implementation."""

from spec_rules import InMemorySpecificationRepository, Specification


def is_positive_number(x: int) -> bool:
    return x > 0


def is_even_number(x: int) -> bool:
    return x % 2 == 0


def is_large_number(x: int) -> bool:
    return x > 100


def test_library_usage_with_repository():
    """Demonstrate how users would use the library: Domain -> Ports -> Adapters."""

    # Create specifications using the functional pattern
    is_positive = Specification(name="is_positive", description="Number is positive", func=is_positive_number)

    is_even = Specification(name="is_even", description="Number is even", func=is_even_number)

    is_large = Specification(name="is_large", description="Number is greater than 100", func=is_large_number)

    # Compose specifications using operators
    is_positive_and_even = is_positive & is_even
    is_positive_or_large = is_positive | is_large

    # Use adapter (in-memory repository)
    repository = InMemorySpecificationRepository()
    repository.save("spec_1", is_positive_and_even)
    repository.save("spec_2", is_positive_or_large)
    repository.save("spec_3", is_large)

    # Users can implement their own evaluation logic
    candidate = 4

    # Retrieve and evaluate specifications
    spec1 = repository.get("spec_1")
    spec2 = repository.get("spec_2")

    assert spec1(candidate) is True  # 4 is positive and even
    assert spec2(candidate) is True  # 4 is positive

    # List all specifications
    all_specs = repository.list_all()
    assert len(all_specs) == 3

    # Evaluate all specifications
    results = {spec_id: spec(candidate) for spec_id, spec in all_specs}
    assert results["spec_1"] is True
    assert results["spec_2"] is True
    assert results["spec_3"] is False  # 4 is not > 100


def test_specification_composition():
    """Test specification pattern with composition."""
    # Test AND composition
    is_positive = Specification(name="is_positive", description="Number is positive", func=is_positive_number)
    positive_and_even = is_positive & is_even_number
    assert positive_and_even(4) is True
    assert positive_and_even(3) is False
    assert positive_and_even(-2) is False

    # Test OR composition
    positive_or_even = is_positive | is_even_number
    assert positive_or_even(4) is True
    assert positive_or_even(3) is True
    assert positive_or_even(-2) is True
    assert positive_or_even(-3) is False

    # Test NOT composition
    not_positive = ~is_positive
    assert not_positive(-1) is True
    assert not_positive(1) is False

    # Test complex composition
    complex_spec = (is_positive & is_even_number) | ~is_positive
    assert complex_spec(4) is True  # positive and even
    assert complex_spec(-1) is True  # not positive
    assert complex_spec(3) is False  # positive but not even


def test_specification_dsl():
    """Test the DSL pattern for fluent specification building."""

    # Using DSL context manager
    with Specification.dsl() as spec:
        complex_spec = spec.and_(name="is_positive", description="Number is positive", func=is_positive_number).and_(
            name="is_even", description="Number is even", func=is_even_number
        )

    # Test the DSL-built specification
    assert complex_spec(4) is True
    assert complex_spec(3) is False
    assert complex_spec(-2) is False

    # Using operators
    is_positive = Specification(name="is_positive", description="Number is positive", func=is_even_number)
    is_even = Specification(name="is_even", description="Number is even", func=is_even_number)

    combined = is_positive & is_even

    assert combined(4) is True
    assert combined(3) is False


def test_specification_with_lambdas():
    """Test composing specifications with plain lambda functions."""

    is_positive = Specification(name="is_positive", description="Number is positive", func=is_positive_number)

    # Compose with a plain lambda
    is_positive_and_even = is_positive & is_even_number

    assert is_positive_and_even(4) is True
    assert is_positive_and_even(3) is False
    assert is_positive_and_even(-2) is False
