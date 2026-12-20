"""Small reusable validation functions used by the models."""
import re

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_PATTERN = re.compile(r"^\+?\d{7,15}$")


def require_text(value, field_name, max_length=150):
    text = "" if value is None else str(value).strip()
    if not text:
        raise ValueError(f"{field_name} cannot be empty")
    if len(text) > max_length:
        raise ValueError(f"{field_name} is too long (max {max_length} characters)")
    return text


def optional_text(value, max_length=20):
    text = "" if value is None else str(value).strip()
    if len(text) > max_length:
        raise ValueError(f"Value is too long (max {max_length} characters)")
    return text or None


def require_int(value, field_name, minimum, maximum=None):
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a whole number") from None
    if number < minimum:
        raise ValueError(f"{field_name} cannot be less than {minimum}")
    if maximum is not None and number > maximum:
        raise ValueError(f"{field_name} cannot be more than {maximum}")
    return number


def optional_email(value):
    text = "" if value is None else str(value).strip()
    if text and not _EMAIL_PATTERN.match(text):
        raise ValueError("Email format is not valid")
    return text or None


def optional_phone(value):
    text = "" if value is None else str(value).strip().replace(" ", "")
    if text and not _PHONE_PATTERN.match(text):
        raise ValueError("Phone must contain 7-15 digits")
    return text or None
