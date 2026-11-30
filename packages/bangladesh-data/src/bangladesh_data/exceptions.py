"""Domain exceptions."""


class BangladeshDataError(Exception):
    """Base exception for the data package."""


class DatasetNotFoundError(BangladeshDataError, KeyError):
    """Raised when a dataset ID is not present in the registry."""


class DatasetValidationError(BangladeshDataError):
    """Raised when dataset metadata or records violate the expected shape."""
