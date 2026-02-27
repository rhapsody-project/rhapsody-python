"""Category manager service."""

from ..repositories import CategoryRepository
from ..schemas import Category


class CategoryManager:
    """Service for category operations."""

    def __init__(self, repository: CategoryRepository) -> None:
        self.repository = repository

    def save_category(self, category: Category) -> Category:
        """Persist a category."""
        return self.repository.save(category)

    def delete_category(self, category_id: int) -> bool:
        """Delete a category by ID."""
        return self.repository.delete(category_id)
