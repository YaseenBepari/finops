"""Database persistence interfaces and PostgreSQL implementation."""

from .base_repository import BaseRepository, StorageResult
from .postgres_repository import PostgresRepository

__all__ = ["BaseRepository", "PostgresRepository", "StorageResult"]
