"""Basic usage examples of the specification-driven rules engine library."""

from spec_rules.repository import InMemorySpecificationRepository
from spec_rules.specification import Specification, spec_rule
import _basic_usage_rules as rules

def example_1_simple_specification():
    """Example 1: Create and evaluate a simple specification."""
    print("=== Example 1: Simple Specification ===")

    # Create a specification

    # Evaluate directly
    print(f"Age 25: {rules.is_adult(25)}")  # True
    print(f"Age 16: {rules.is_adult(16)}")  # False

    # Or store in repository for later use
    repo = InMemorySpecificationRepository()
    repo.save("adult_check", rules.is_adult)
    retrieved_spec = repo.get("adult_check")
    print(f"Retrieved spec evaluates 20: {retrieved_spec(20)}")  # True
    print()


def example_2_composite_specifications():
    """Example 2: Compose specifications with AND, OR, NOT."""
    print("=== Example 2: Composite Specifications ===")
    def is_positive_number(x: int) -> bool:
        return x > 0
    # Create base specifications
    is_positive = Specification(
        name="is_positive",
        description="Number is positive",
        func=is_positive_number
    )

    # Compose specifications
    positive_and_even = is_positive & rules.is_even
    positive_or_small = is_positive | rules.is_small
    not_even = ~rules.is_even

    # Store composed specifications
    specs = {
        "Positive Even": positive_and_even,
        "Positive or Small": positive_or_small,
        "Odd Numbers": not_even,
    }

    # Evaluate with different candidates
    candidates = [4, 3, -2]

    for candidate in candidates:
        print(f"\nEvaluating {candidate}:")
        for name, spec in specs.items():
            result = spec(candidate)
            print(f"  {name}: {result}")
    print()



def example_3_specification_repository():
    """Example 3: Using specification repository for persistence."""
    print("=== Example 3: Specification Repository ===")

    # Store in repository
    repo = InMemorySpecificationRepository()
    repo.save("vip_spec", rules.is_vip)
    repo.save("premium_spec", rules.is_premium)
    repo.save("regular_spec", rules.is_regular)

    # User implements their own evaluation logic
    customer_score = 75

    # Evaluate against all specifications
    all_specs = repo.list_all()
    for spec_id, spec in all_specs:
        result = spec(customer_score)
        print(f"{spec.name}: {result}")

    # Find first matching specification
    first_match = next((spec for spec_id, spec in all_specs if spec(customer_score)), None)
    if first_match:
        print(f"\nCustomer score {customer_score} matches: {first_match.name}")
    print()


def example_4_swappable_adapters():
    """Example 4: Demonstrate adapter swapping (Hexagonal Architecture)."""
    print("=== Example 4: Swappable Adapters ===")

    # Use in-memory adapter
    memory_repo = InMemorySpecificationRepository()
    memory_repo.save("validation", rules.is_positive_number)

    retrieved_spec = memory_repo.get("validation")
    print(f"Using Memory Adapter: {retrieved_spec(5)}")

    print("Adapters are swappable without changing domain logic!")
    print()


def example_5_dsl_pattern():
    """Example 5: Using the DSL pattern for fluent specification building."""
    print("=== Example 5: DSL Pattern ===")

    def is_adult(person: dict) -> bool:
        return person['age'] >= 18


    def has_license(person: dict) -> bool:
        return person.get('has_license', False)

    # Using DSL context manager

    with Specification.dsl() as spec:
        age_check = spec.and_(
            name="is_adult",
            description="Age is 18 or older",
            func=is_adult
        ).and_(
            name="has_license",
            description="Has driver's license",
            func=has_license
        )

    # Test with different candidates
    person1 = {'age': 25, 'has_license': True}
    person2 = {'age': 16, 'has_license': False}
    person3 = {'age': 20, 'has_license': False}

    print(f"Person 1 (25, licensed): {age_check(person1)}")
    print(f"Person 2 (16, no license): {age_check(person2)}")
    print(f"Person 3 (20, no license): {age_check(person3)}")

    # Using operators for composition
    is_even_and_positive = rules.is_positive_number & rules.is_even

    print(f"Number 4: {is_even_and_positive(4)}")
    print(f"Number 3: {is_even_and_positive(3)}")
    print()


def example_6_decorator_pattern():
    """Example 6: Using the @spec_rule decorator."""
    print("=== Example 6: Decorator Pattern ===")

    # Define specifications using decorator


    # Use as regular functions
    print(f"Age 25 is adult: {rules.check_age(25)}")
    print(f"Age 16 is adult: {rules.check_age(16)}")

    # But they're also composable!
    positive_and_even = rules.check_positive & rules.check_even
    print(f"\n4 is positive and even: {positive_and_even(4)}")
    print(f"3 is positive and even: {positive_and_even(3)}")
    print(f"-2 is positive and even: {positive_and_even(-2)}")

    # Mix decorated and regular specifications
    complex_spec = rules.check_positive & rules.check_even & rules.is_small

    print(f"\n4 is positive, even, and small: {complex_spec(4)}")
    print(f"12 is positive, even, and small: {complex_spec(12)}")

    # Store decorated specifications in repository
    repo = InMemorySpecificationRepository()
    repo.save("age_check", rules.check_age)
    repo.save("positive_check", rules.check_positive)

    retrieved = repo.get("age_check")
    print(f"\nRetrieved age check for 30: {retrieved(30)}")
    print()


if __name__ == "__main__":
    example_1_simple_specification()
    example_2_composite_specifications()
    example_3_specification_repository()
    example_4_swappable_adapters()
    example_5_dsl_pattern()
    example_6_decorator_pattern()

