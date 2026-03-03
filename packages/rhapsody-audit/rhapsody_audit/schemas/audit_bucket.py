"""Audit Bucket schema.

This module provides an in-memory container for grouping audits by date.
"""

from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from .audit import Audit


class AuditBucket(BaseModel):
    """Bucket of audits for a specific date."""

    date: datetime = Field(description="Date used for grouping audit records")
    audits: List[Audit] = Field(
        default_factory=list, description="Grouped audit records"
    )

    def add_audit(self, audit: Audit) -> "AuditBucket":
        """Add an audit record to the bucket."""
        self.audits.append(audit)
        return self

    def get_audits(self) -> List[Audit]:
        """Return audits in the bucket."""
        return list(self.audits)

    def get_date(self) -> datetime:
        """Return the bucket date."""
        return self.date
