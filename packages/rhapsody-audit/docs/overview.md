# Rhapsody Audit Overview

Rhapsody Audit provides a framework-agnostic set of types and interfaces for
recording audit activity. It mirrors the PHP AuditBundle concepts while leaving
storage and application wiring to concrete implementations.

## Core Concepts

- Audit: A record of an auditable action (name, username, ip, date).
- Context: Additional details that group and describe an audit event.
- Message: Displayable text describing an audit event.
- Subject: The domain entity associated with the audit.
- Event: A lightweight carrier for subject/user information.
- Bucket: An in-memory grouping of audits by date.

## Context Groups

Two default context groups mirror the PHP bundle:

- security: Authentication and authorization events.
- error: Exception and failure events.

## Extension Points

- AuditRepository: Abstract storage interface for persistence and queries.
- AuditManagerInterface: Base manager contract for creating and recording audits.
- RhapsodyAuditManagerBase: Default implementation that can be backed by a repository.

## Suggested Usage Patterns

- Use `AuditContext` for domain object activity (e.g., user actions).
- Use `AuthenticationAuditContext` and `AuthenticationFailureAuditContext` for
  security events.
- Use `ErrorAuditContext` when exceptions need to be recorded.
