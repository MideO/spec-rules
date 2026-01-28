from typing import Protocol

from spec_rules.specification import Specification


class SpecificationRepository[T](Protocol):
    """
    Port (interface) for specification persistence.
    Adapters can implement this interface to provide different storage mechanisms.

    Generic over T - the type of candidate the specifications evaluate.
    """

    def save(self, spec_id: str, specification: Specification[T]) -> None:
        """Save a specification."""
        ...

    def get(self, spec_id: str) -> Specification[T] | None:
        """Retrieve a specification by ID."""
        ...

    def delete(self, spec_id: str) -> None:
        """Delete a specification."""
        ...

    def list_all(self) -> list[tuple[str, Specification[T]]]:
        """List all specifications."""
        ...


class InMemorySpecificationRepository[T]:
    """
    Default in-memory implementation of SpecificationRepository.

    This is a simple reference implementation provided for convenience and testing.
    It stores specifications in a dictionary with no persistence between sessions.

    For production use cases, consider implementing your own repository adapter:
    - FileSpecificationRepository: Pickle-based file storage
    - DatabaseSpecificationRepository: SQL/NoSQL database storage
    - CacheRepository: Redis/Memcached storage
    - CloudStorageRepository: S3/GCS/Azure Blob storage

    This implementation is NOT thread-safe and NOT persistent.
    All data is lost when the process terminates.

    Example:
        >>> repo = InMemorySpecificationRepository[int]()
        >>> spec = Specification("positive", "Check positive", lambda x: x > 0)
        >>> repo.save("check_positive", spec)
        >>> retrieved = repo.get("check_positive")
        >>> retrieved(5)
        True
    """

    def __init__(self) -> None:
        """Initialize an empty in-memory storage."""
        self._storage: dict[str, Specification[T]] = {}

    def save(self, spec_id: str, specification: Specification[T]) -> None:
        """
        Save a specification to memory.

        Args:
            spec_id: Unique identifier for the specification
            specification: The specification to store
        """
        self._storage[spec_id] = specification

    def get(self, spec_id: str) -> Specification[T] | None:
        """
        Retrieve a specification by ID.

        Args:
            spec_id: The specification identifier

        Returns:
            The specification if found, None otherwise
        """
        return self._storage.get(spec_id)

    def delete(self, spec_id: str) -> None:
        """
        Delete a specification from memory.

        Args:
            spec_id: The specification identifier to delete
        """
        if spec_id in self._storage:
            del self._storage[spec_id]

    def list_all(self) -> list[tuple[str, Specification[T]]]:
        """
        List all stored specifications.

        Returns:
            List of (spec_id, specification) tuples
        """
        return list(self._storage.items())
