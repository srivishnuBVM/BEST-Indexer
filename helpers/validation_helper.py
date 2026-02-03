"""Validation utilities for field values."""

from typing import Any, Optional


def has_content(value: Any) -> bool:
    """True if value is not None and has non-whitespace content after stripping."""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return bool(str(value).strip())


def is_valid_string(value: Any) -> bool:
    """True if value is a string with non-whitespace content after stripping."""
    return isinstance(value, str) and bool(value.strip())


def get_stripped_string(value: Any) -> Optional[str]:
    """Return stripped string if valid, else None."""
    if is_valid_string(value):
        return value.strip()
    return None
