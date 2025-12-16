import hashlib
import pytest
from json_redactor.redactors import MaskRedactor, HashRedactor


class TestMaskRedactor:
    """Tests for MaskRedactor."""

    def test_redact_string(self):
        redactor = MaskRedactor()
        assert redactor.redact("secret") == "***REDACTED***"

    def test_redact_number(self):
        redactor = MaskRedactor()
        assert redactor.redact(12345) == "***REDACTED***"

    def test_redact_boolean(self):
        redactor = MaskRedactor()
        assert redactor.redact(True) == "***REDACTED***"

    def test_redact_none(self):
        redactor = MaskRedactor()
        assert redactor.redact(None) == "***REDACTED***"

    def test_redact_dict(self):
        redactor = MaskRedactor()
        assert redactor.redact({"key": "value"}) == "***REDACTED***"

    def test_redact_list(self):
        redactor = MaskRedactor()
        assert redactor.redact([1, 2, 3]) == "***REDACTED***"


class TestHashRedactor:
    """Tests for HashRedactor."""

    def test_redact_string(self):
        redactor = HashRedactor()
        result = redactor.redact("secret")
        expected = hashlib.sha256("secret".encode("utf-8")).hexdigest()
        assert result == expected

    def test_redact_number(self):
        redactor = HashRedactor()
        result = redactor.redact(12345)
        expected = hashlib.sha256("12345".encode("utf-8")).hexdigest()
        assert result == expected

    def test_redact_boolean(self):
        redactor = HashRedactor()
        result = redactor.redact(True)
        expected = hashlib.sha256("True".encode("utf-8")).hexdigest()
        assert result == expected

    def test_redact_none(self):
        redactor = HashRedactor()
        result = redactor.redact(None)
        expected = hashlib.sha256("None".encode("utf-8")).hexdigest()
        assert result == expected

    def test_redact_consistent(self):
        """Same input should produce same hash."""
        redactor = HashRedactor()
        result1 = redactor.redact("test")
        result2 = redactor.redact("test")
        assert result1 == result2

    def test_redact_different_values(self):
        """Different inputs should produce different hashes."""
        redactor = HashRedactor()
        result1 = redactor.redact("test1")
        result2 = redactor.redact("test2")
        assert result1 != result2

    def test_hash_length(self):
        """SHA-256 hash should be 64 characters (hex)."""
        redactor = HashRedactor()
        result = redactor.redact("any value")
        assert len(result) == 64
        assert all(c in "0123456789abcdef" for c in result)
