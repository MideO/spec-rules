# Specification-Driven Rules Library - Hexagonal Architecture

## Overview

This is a **library** (not an application) that provides a generic, specification-driven rules framework using **Hexagonal Architecture** (Ports and Adapters pattern). The design emphasizes clean separation of concerns, testability, flexibility, and **picklability** for filesystem persistence.

## Architecture Layers

### 1. Domain Layer (`src/spec_rules/specification.py`)
**Core business logic - No external dependencies**

- **Specification[T]**: Generic callable class implementing the Specification Pattern
  - Composable with operators: `&` (AND), `|` (OR), `~` (NOT)
  - Fully picklable for filesystem persistence
  - Supports DSL pattern via context manager
  - Type-safe with Python 3.13 generic syntax
- **@spec_rule**: Decorator to convert any function into a Specification

**Key Principles:**
- Pure business logic
- No infrastructure dependencies
- Framework-agnostic
- Highly testable
- **No lambda functions** (they're not picklable)
- All specifications must be picklable

### 2. Ports Layer (`src/spec_rules/repository.py`)
**Interfaces defining contracts**

- **SpecificationRepository[T]**: Port for specification persistence (Protocol)

**Key Principles:**
- Define what the domain needs from the outside world
- No implementation details
- Dependency inversion principle
- Generic over type T

### 3. Adapters Layer (`src/spec_rules/repository.py`)
**External implementations of ports**

Current implementations:
- **InMemorySpecificationRepository[T]**: Default in-memory storage (reference implementation)

Future implementations:
- **FileSpecificationRepository[T]**: Pickle-based file storage
- **DatabaseSpecificationRepository[T]**: SQL/NoSQL database storage
- **CacheRepository[T]**: Redis/Memcached adapter

**Key Principles:**
- Implement port interfaces
- Handle external system details
- Swappable implementations
- Generic over type T

## Directory Structure

```
src/
└── spec_rules/                 # Main package
    ├── __init__.py             # Exports: Specification, spec_rule, SpecificationRepository, InMemorySpecificationRepository
    ├── specification.py        # Specification[T] class and @spec_rule decorator (Domain)
    └── repository.py           # SpecificationRepository[T] protocol (Port) and InMemorySpecificationRepository[T] (Adapter)
```

**Note:** This is a library, not an application. There is no application layer or opinionated use cases - users compose specifications as they see fit.

## Usage Examples

### Example 1: Basic Specification with Named Function

```python
from spec_rules.specification import Specification

# Define a named function (required for picklability)
def is_adult(age: int) -> bool:
    return age >= 18

# Create a specification
adult_spec = Specification(
    name="is_adult",
    description="Person is 18 or older",
    func=is_adult
)

# Evaluate
print(adult_spec(25))  # True
print(adult_spec(16))  # False
```

### Example 2: Using the @spec_rule Decorator

```python
from spec_rules.specification import spec_rule

@spec_rule(name="age_check", description="Check if age is valid")
def check_age(age: int) -> bool:
    return 18 <= age <= 120

# Use it directly
print(check_age(30))  # True
```

### Example 3: Composing Specifications

```python
from spec_rules.specification import Specification

def is_positive(x: int) -> bool:
    return x > 0

def is_even(x: int) -> bool:
    return x % 2 == 0

# Create specifications
positive_spec = Specification("positive", "Positive number", is_positive)
even_spec = Specification("even", "Even number", is_even)

# Compose with operators
positive_and_even = positive_spec & even_spec  # AND
positive_or_even = positive_spec | even_spec   # OR
not_positive = ~positive_spec                  # NOT

# Evaluate
print(positive_and_even(4))   # True
print(positive_and_even(-2))  # False
```

### Example 4: Persistence with Repository

```python
from spec_rules.specification import Specification
from spec_rules.repository import InMemorySpecificationRepository
import pickle

def is_valid(x: int) -> bool:
    return x > 0

# Create specification
spec = Specification("valid", "Valid input", is_valid)

# Store in repository
repo = InMemorySpecificationRepository()
repo.save("validation", spec)

# Retrieve and use
retrieved = repo.get("validation")
print(retrieved(5))  # True

# Specifications are picklable
pickled = pickle.dumps(spec)
unpickled = pickle.loads(pickled)
print(unpickled(10))  # True
```

### Example 5: DSL Pattern

```python
from spec_rules.specification import Specification

def is_positive(x: int) -> bool:
    return x > 0

def is_even(x: int) -> bool:
    return x % 2 == 0

# Use DSL context manager
with Specification.dsl() as spec:
    combined = spec.and_("positive", "Positive", is_positive).and_("even", "Even", is_even)

print(combined(4))   # True
print(combined(-2))  # False
```

## Key Features

1. **Picklable**: All specifications can be serialized to filesystem (no lambdas allowed)
2. **Type-Safe**: Full generic type support with Python 3.13 syntax (`Specification[T]`)
3. **Composable**: Use operators (`&`, `|`, `~`) or DSL pattern to combine specifications
4. **Testable**: Domain logic can be tested without any infrastructure
5. **Flexible**: Swap adapters (memory → file → database) without changing domain
6. **Clean**: Clear separation of concerns with hexagonal architecture
7. **Library-First**: No opinionated application layer - users compose as they need

## Design Patterns Used

- **Hexagonal Architecture**: Ports and Adapters pattern
- **Specification Pattern**: Composable business rules
- **Repository Pattern**: Abstract data access through ports
- **Dependency Inversion**: Domain defines interfaces (ports), adapters implement them
- **Composite Pattern**: Specification composition (AND, OR, NOT)
- **Decorator Pattern**: `@spec_rule` decorator for function-to-specification conversion
- **Protocol Pattern**: Using Python protocols for structural subtyping

## Important Constraints

### No Lambda Functions
Lambda functions are **not allowed** because they cannot be pickled:

```python
# BAD - Lambda functions are not picklable
bad_spec = Specification("test", "Test", lambda x: x > 0)

# GOOD - Use named functions
def is_positive(x: int) -> bool:
    return x > 0

good_spec = Specification("test", "Test", is_positive)

# GOOD - Or use the decorator
@spec_rule(name="test", description="Test")
def check_positive(x: int) -> bool:
    return x > 0
```

### Pickle Protocol
All specifications implement the `__reduce__` protocol for proper pickling:
- Simple specifications pickle their function reference
- Composed specifications (AND, OR, NOT) reconstruct using module-level functions
- This ensures composed specifications remain picklable

## Future Enhancements

1. **FileSpecificationRepository**: Pickle-based file storage adapter
2. **DatabaseSpecificationRepository**: SQL/NoSQL database adapter
3. **Specification versioning**: Track changes to specifications over time
4. **Specification validation**: Validate specifications before persistence
5. **Performance optimizations**: Caching, lazy evaluation
6. **Additional operators**: XOR, NAND, NOR, etc.

