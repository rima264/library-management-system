"""Application-specific errors, so the UI can show friendly messages."""


class LibraryError(Exception):
    """A business rule was broken (e.g. no copies left to borrow)."""


class DatabaseError(LibraryError):
    """A database operation failed (duplicate value, linked records, ...)."""
