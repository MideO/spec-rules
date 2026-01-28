Specification-Driven Rules Library
====================================

A lightweight, generic specification library built with **Hexagonal Architecture** principles, emphasizing composability, type safety, and persistence.

Features
--------

* **Specification Pattern**: Composable business rules with ``&``, ``|``, ``~`` operators
* **Hexagonal Architecture**: Clean separation between domain, ports, and adapters
* **Picklable**: All specifications can be serialized to filesystem
* **Type-Safe**: Full generic type support with Python 3.13 syntax
* **Pluggable Repositories**: Swap between memory, file, or database storage
* **Decorator Support**: ``@spec_rule`` decorator for easy specification creation
* **DSL Pattern**: Fluent API for building complex specifications
* **Zero Dependencies**: Pure Python library with no runtime dependencies

Quick Start
-----------

Installation
~~~~~~~~~~~~

For development::

    make install  # Installs with dev dependencies

For production::

    pip install spec-rules

Basic Usage
~~~~~~~~~~~

.. code-block:: python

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
    print(is_adult(25))           # True

Important Constraints
~~~~~~~~~~~~~~~~~~~~~

**No Lambda Functions**: Lambda functions are not allowed because they cannot be pickled.

.. code-block:: python

    # BAD - This will fail when pickling
    bad_spec = Specification("test", "Test", lambda x: x > 0)

    # GOOD - Use named functions
    def is_positive(x: int) -> bool:
        return x > 0

    good_spec = Specification("test", "Test", is_positive)

API Reference
-------------

.. toctree::
   :maxdepth: 2
   :caption: Contents:

   api/domain
   api/ports
   api/adapters

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`

