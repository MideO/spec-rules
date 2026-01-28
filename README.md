# Specification-Driven Rules Library

A lightweight, generic specification library built with **Hexagonal Architecture** principles, emphasizing composability, type safety, and persistence.

## Features

- **Specification Pattern**: Composable business rules with `&`, `|`, `~` operators
- **Hexagonal Architecture**: Clean separation between domain, ports, and adapters
- **Picklable**: All specifications can be serialized to filesystem
- **Type-Safe**: Full generic type support with Python 3.13 syntax
- **Pluggable Repositories**: Swap between memory, file, or database storage
- **Decorator Support**: `@spec_rule` decorator for easy specification creation
- **DSL Pattern**: Fluent API for building complex specifications
- **Well-Tested**: Comprehensive test coverage (31 tests)
- **Modern Python**: Python 3.13+ with native generic syntax
- **Zero Dependencies**: Pure Python library with no runtime dependencies

## Quick Start

### Installation

For development:
```bash
make install  # Installs with dev dependencies (pytest, ruff, mypy)
```

For production:
```bash
pip install dist/spec_rules-0.1.0-py3-none-any.whl
```

### Basic Usage

```python
from spec_rules.specification import Specification, spec_rule

# Method 1: Using named functions
def is_positive(x: int) -> bool:
    return x > 0

def is_even(x: int) -> bool:
    return x % 2 == 0

positive_spec = Specification("positive", "Positive number", is_positive)
even_spec = Specification("even", "Even number", is_even)

# Method 2: Using the @spec_rule decorator
@spec_rule(name="adult_check", description="Check if adult")
def is_adult(age: int) -> bool:
    return age >= 18

# Compose specifications with operators
positive_and_even = positive_spec & even_spec  # AND
positive_or_even = positive_spec | even_spec   # OR
not_positive = ~positive_spec                  # NOT

# Evaluate
print(positive_and_even(4))   # True
print(positive_and_even(-2))  # False
print(is_adult(25))           # True

# Persist specifications
from spec_rules.repository import InMemorySpecificationRepository

repo = InMemorySpecificationRepository()
repo.save("validation", positive_and_even)
retrieved = repo.get("validation")
print(retrieved(6))  # True
```

## Architecture

This library follows **Hexagonal Architecture** (Ports and Adapters):

```
┌─────────────────────────────────────────────────────────┐
│                    External World                        │
│         (File System, Database, Memory, Cache)           │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────▼──────────────┐
         │   Adapters Layer         │
         │  (Implementations)       │
         │  - InMemoryRepository    │
         │  - FileRepository (TODO) │
         │  - DBRepository (TODO)   │
         └───────────┬──────────────┘
                     │
         ┌───────────▼──────────────┐
         │   Ports Layer            │
         │  (Interfaces/Protocols)  │
         │  - ISpecificationRepo[T] │
         └───────────┬──────────────┘
                     │
         ┌───────────▼──────────────┐
         │   Domain Layer           │
         │  (Business Logic)        │
         │  - Specification[T]      │
         │  - @spec_rule decorator  │
         └──────────────────────────┘
```

**Note:** This is a library, not an application. There is no application layer - users compose specifications as they need.

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed documentation.

## Project Structure

```
src/
└── spec_rules/                 # Main package
    ├── __init__.py             # Exports: Specification, spec_rule, SpecificationRepository, InMemorySpecificationRepository
    ├── specification.py        # Specification[T] class and @spec_rule decorator
    └── repository.py           # SpecificationRepository[T] protocol and InMemorySpecificationRepository[T]
```

## Development

### Setup Development Environment

```bash
make install  # Install with dev dependencies
```

### Run Tests

```bash
make test
```

### Lint Code

```bash
make lint
```

### Format Code

```bash
make format
```

### Type Check

```bash
make type-check
```

### Run All Checks

```bash
make check
```

### Build Wheel

```bash
make build  # Creates dist/spec_rules-0.1.0-py3-none-any.whl
```

## Examples

See [examples/basic_usage.py](examples/basic_usage.py) for comprehensive examples:

```bash
PYTHONPATH=. python3 examples/basic_usage.py
```

## Important Constraints

### No Lambda Functions

Lambda functions are **not allowed** because they cannot be pickled:

```python
# BAD - This will fail when pickling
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

## Roadmap

- [ ] File-based repository adapter (pickle-based)
- [ ] Database repository adapter (SQLAlchemy)
- [ ] Specification versioning
- [ ] Specification validation
- [ ] Performance optimizations (caching, lazy evaluation)
- [ ] Additional operators (XOR, NAND, NOR)


## Contributing

This project emphasizes:
- Clean architecture principles
- Test-driven development
- Type safety with Python 3.13 generics
- Comprehensive documentation
- Zero runtime dependencies

## License

MIT

## Author

Mide O

