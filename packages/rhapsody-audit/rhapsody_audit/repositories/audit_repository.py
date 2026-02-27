"""Audit Repository Interface.

This module contains the abstract AuditRepository interface for data access operations.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional, Dict, Any

from ..schemas import Audit


class AuditRepository(ABC):
    """Abstract repository interface for audit data access operations.

    This repository defines the interface for audit data access methods.
    Concrete implementations should extend this class and provide their own
    database-specific implementations.
    """

    @abstractmethod
    def find_one_by_id(self, audit_id: int) -> Optional[Audit]:
        """Find a single audit record by ID.

        Args:
            audit_id: ID of the audit record to find

        Returns:
            Audit record if found, None otherwise
        """
        pass

    @abstractmethod
    def find_by(
        self,
        filters: Dict[str, Any],
        order_by: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[Audit]:
        """Find audit records with filters.

        Args:
            filters: Dictionary of field filters
            order_by: Field to order by (defaults to date desc)
            limit: Maximum number of records to return
            offset: Number of records to skip

        Returns:
            List of audit records matching the filters
        """
        pass

    @abstractmethod
    def find_all_by_context_group(
        self,
        group: str,
        limit: Optional[int] = None
    ) -> List[Audit]:
        """Find all audit records by context group.

        Args:
            group: Context group to filter by
            limit: Maximum number of records to return

        Returns:
            List of audit records for the specified group
        """
        pass

    @abstractmethod
    def find_all_by_dates(
        self,
        start_date: datetime,
        end_date: datetime,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> List[Audit]:
        """Find audit records within a date range.

        Args:
            start_date: Start date for the range
            end_date: End date for the range
            limit: Maximum number of records to return
            offset: Number of records to skip

        Returns:
            List of audit records within the date range
        """
        pass

    @abstractmethod
    def save(self, audit: Audit) -> Audit:
        """Save an audit record to the database.

        Args:
            audit: Audit record to save

        Returns:
            Saved audit record with updated ID
        """
        pass

    @abstractmethod
    def delete(self, audit_id: int) -> bool:
        """Delete an audit record by ID.

        Args:
            audit_id: ID of the audit record to delete

        Returns:
            True if deleted, False if not found
        """
        pass

    @abstractmethod
    def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count audit records.

        Args:
            filters: Optional filters to apply

        Returns:
            Number of audit records
        """
        pass
