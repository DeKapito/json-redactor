import pytest
from json_redactor.matchers import (
    SimpleKeyMatcher,
    RegexKeyMatcher,
    CompositeKeyMatcher,
    create_matcher,
)


class TestSimpleKeyMatcher:
    """Tests for SimpleKeyMatcher."""

    def test_exact_match(self):
        matcher = SimpleKeyMatcher(["email", "password"])
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("password")

    def test_case_insensitive(self):
        matcher = SimpleKeyMatcher(["Email", "PASSWORD"])
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("EMAIL")
        assert matcher.is_sensitive("password")
        assert matcher.is_sensitive("Password")

    def test_no_match(self):
        matcher = SimpleKeyMatcher(["email", "password"])
        assert not matcher.is_sensitive("name")
        assert not matcher.is_sensitive("username")

    def test_whitespace_handling(self):
        matcher = SimpleKeyMatcher([" email ", " password "])
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("password")

    def test_empty_keys_ignored(self):
        matcher = SimpleKeyMatcher(["email", "", "  ", "password"])
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("password")
        assert not matcher.is_sensitive("")
        assert not matcher.is_sensitive("  ")

    def test_empty_list(self):
        matcher = SimpleKeyMatcher([])
        assert not matcher.is_sensitive("anything")


class TestRegexKeyMatcher:
    """Tests for RegexKeyMatcher."""

    def test_simple_pattern(self):
        matcher = RegexKeyMatcher([r".*email.*"])
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("user_email")
        assert matcher.is_sensitive("email_address")

    def test_multiple_patterns(self):
        matcher = RegexKeyMatcher([r".*ssn.*", r".*password.*"])
        assert matcher.is_sensitive("ssn")
        assert matcher.is_sensitive("user_ssn")
        assert matcher.is_sensitive("password")
        assert matcher.is_sensitive("new_password")

    def test_no_match(self):
        matcher = RegexKeyMatcher([r".*email.*"])
        assert not matcher.is_sensitive("name")
        assert not matcher.is_sensitive("username")

    def test_case_sensitive_by_default(self):
        matcher = RegexKeyMatcher([r"Email"])
        assert matcher.is_sensitive("Email")
        assert not matcher.is_sensitive("email")

    def test_case_insensitive_pattern(self):
        matcher = RegexKeyMatcher([r"(?i)email"])
        assert matcher.is_sensitive("Email")
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("EMAIL")

    def test_anchored_pattern(self):
        matcher = RegexKeyMatcher([r"^email$"])
        assert matcher.is_sensitive("email")
        assert not matcher.is_sensitive("user_email")
        assert not matcher.is_sensitive("email_address")

    def test_invalid_regex(self):
        with pytest.raises(ValueError, match="Invalid regex pattern"):
            RegexKeyMatcher([r"[invalid("])

    def test_empty_patterns_ignored(self):
        matcher = RegexKeyMatcher([r"email", "", "  "])
        assert matcher.is_sensitive("email")

    def test_empty_list(self):
        matcher = RegexKeyMatcher([])
        assert not matcher.is_sensitive("anything")


class TestCompositeKeyMatcher:
    """Tests for CompositeKeyMatcher."""

    def test_multiple_matchers(self):
        composite = CompositeKeyMatcher()
        composite.add_matcher(SimpleKeyMatcher(["email"]))
        composite.add_matcher(RegexKeyMatcher([r".*ssn.*"]))

        assert composite.is_sensitive("email")
        assert composite.is_sensitive("ssn")
        assert composite.is_sensitive("user_ssn")
        assert not composite.is_sensitive("name")

    def test_empty_composite(self):
        composite = CompositeKeyMatcher()
        assert not composite.is_sensitive("anything")

    def test_or_logic(self):
        """Should match if ANY matcher matches."""
        composite = CompositeKeyMatcher()
        composite.add_matcher(SimpleKeyMatcher(["email"]))
        composite.add_matcher(SimpleKeyMatcher(["password"]))

        assert composite.is_sensitive("email")
        assert composite.is_sensitive("password")


class TestCreateMatcher:
    """Tests for create_matcher factory function."""

    def test_keys_only(self):
        matcher = create_matcher(["email", "password"], [])
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("password")
        assert not matcher.is_sensitive("name")

    def test_patterns_only(self):
        matcher = create_matcher([], [r".*ssn.*"])
        assert matcher.is_sensitive("ssn")
        assert matcher.is_sensitive("user_ssn")
        assert not matcher.is_sensitive("email")

    def test_keys_and_patterns(self):
        matcher = create_matcher(["email"], [r".*ssn.*"])
        assert matcher.is_sensitive("email")
        assert matcher.is_sensitive("ssn")
        assert matcher.is_sensitive("user_ssn")

    def test_empty_both_raises_error(self):
        with pytest.raises(ValueError, match="At least one of keys or patterns"):
            create_matcher([], [])

        with pytest.raises(ValueError, match="At least one of keys or patterns"):
            create_matcher(None, None)
