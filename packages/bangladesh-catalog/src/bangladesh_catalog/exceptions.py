"""Catalog generation exceptions."""


class CatalogError(Exception):
    """Base catalog exception."""


class DatasetIngestionError(CatalogError):
    """Raised when a dataset directory cannot be ingested."""


class CatalogValidationError(CatalogError):
    """Raised when catalog validation fails in strict mode."""
