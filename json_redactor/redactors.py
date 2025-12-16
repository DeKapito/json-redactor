import hashlib
from abc import ABC, abstractmethod
from typing import Any


class Redactor(ABC):
    """
    Abstract base class for redaction modes.
    """

    @abstractmethod
    def redact(self, value: Any) -> str:
        pass


class MaskRedactor(Redactor):
    """
    Replaces sensitive values with a fixed mask string.
    """

    MASK_VALUE = "***REDACTED***"

    def redact(self, value: Any) -> str:
        return self.MASK_VALUE


class HashRedactor(Redactor):
    """
    Replaces sensitive values with their SHA-256 hash.
    """

    def redact(self, value: Any) -> str:
        return hashlib.sha256(str(value).encode("utf-8")).hexdigest()
