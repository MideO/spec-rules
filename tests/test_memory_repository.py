"""Unit tests for in-memory repository adapters."""

from spec_rules.repository import InMemorySpecificationRepository
from spec_rules.specification import Specification


def func(x: int) -> bool:
    return x > 0


def test_save_and_get_specification():
    """Test saving and retrieving a specification."""
    repo = InMemorySpecificationRepository()
    spec = Specification("positive", "Positive number", func)

    repo.save("spec_1", spec)
    retrieved = repo.get("spec_1")

    assert retrieved is not None
    assert retrieved.name == "positive"
    assert retrieved(5) is True


def test_get_nonexistent_specification():
    """Test getting a specification that doesn't exist."""
    repo = InMemorySpecificationRepository()

    result = repo.get("nonexistent")

    assert result is None


def test_delete_specification():
    """Test deleting a specification."""
    repo = InMemorySpecificationRepository()
    spec = Specification("test", "Test", func)

    repo.save("spec_1", spec)
    assert repo.get("spec_1") is not None

    repo.delete("spec_1")
    assert repo.get("spec_1") is None


def test_delete_nonexistent_specification():
    """Test deleting a specification that doesn't exist (should not error)."""
    repo = InMemorySpecificationRepository()

    # Should not raise an error
    repo.delete("nonexistent")


def test_list_all_specifications():
    """Test listing all specifications."""
    repo = InMemorySpecificationRepository()
    spec1 = Specification("spec1", "First", func)
    spec2 = Specification("spec2", "Second", func)

    repo.save("s1", spec1)
    repo.save("s2", spec2)

    all_specs = repo.list_all()

    assert len(all_specs) == 2
    spec_ids = [spec_id for spec_id, _ in all_specs]
    assert "s1" in spec_ids
    assert "s2" in spec_ids


def test_list_all_empty():
    """Test listing all when repository is empty."""
    repo = InMemorySpecificationRepository()

    all_specs = repo.list_all()

    assert len(all_specs) == 0


def test_overwrite_specification():
    """Test that saving with same ID overwrites."""
    repo = InMemorySpecificationRepository()
    spec1 = Specification("first", "First", func)
    spec2 = Specification("second", "Second", func)

    repo.save("spec_1", spec1)
    repo.save("spec_1", spec2)

    retrieved = repo.get("spec_1")
    assert retrieved.name == "second"
