import re
from abc import ABC, abstractmethod
from typing import Iterable, List, Pattern, Set


class KeyMatcher(ABC):
    """
    Abstract base class for key matchers.

    Key matchers determine whether a given JSON key should be
    considered sensitive and thus subject to redaction.
    """

    @abstractmethod
    def is_sensitive(self, key: str) -> bool:
        """
        Check if the given key is sensitive.
        """
        pass


class SimpleKeyMatcher(KeyMatcher):
    """
    Matches keys against a set of sensitive key names.

    Matching is case-insensitive
    """

    def __init__(self, keys: Iterable[str]):
        self._keys: Set[str] = {k.lower().strip() for k in keys if len(k.strip()) > 0}

    def is_sensitive(self, key: str) -> bool:
        return key.lower() in self._keys


class RegexKeyMatcher(KeyMatcher):
    """
    Matches keys against regular expression patterns.
    """

    def __init__(self, patterns: Iterable[str]):
        self._patterns: List[Pattern] = []
        for pattern in patterns:
            pattern = pattern.strip()
            if len(pattern) == 0:
                continue
            try:
                self._patterns.append(re.compile(pattern))
            except re.error as e:
                raise ValueError(f"Invalid regex pattern '{pattern}': {e}")

    def is_sensitive(self, key: str) -> bool:
        """Check if key matches any regex pattern."""
        return any(pattern.search(key) for pattern in self._patterns)


class CompositeKeyMatcher(KeyMatcher):
    """
    Combines multiple matchers using OR logic.

    This allows using both simple keys and regex patterns together.
    """

    def __init__(self):
        self._matchers: List[KeyMatcher] = []

    def is_sensitive(self, key: str) -> bool:
        return any(matcher.is_sensitive(key) for matcher in self._matchers)

    def add_matcher(self, matcher: KeyMatcher) -> None:
        self._matchers.append(matcher)


def create_matcher(keys: Iterable[str], patterns: Iterable[str]) -> KeyMatcher:
    if not (keys or patterns):
        raise ValueError("At least one of keys or patterns must be provided")

    matcher = CompositeKeyMatcher()

    if keys:
        matcher.add_matcher(SimpleKeyMatcher(keys))
    if patterns:
        matcher.add_matcher(RegexKeyMatcher(patterns))

    return matcher
