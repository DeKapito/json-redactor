import io
import json
import pytest
from json_redactor.processors import StreamJsonProcessor
from json_redactor.redactors import MaskRedactor, HashRedactor
from json_redactor.matchers import SimpleKeyMatcher
from json_redactor.exceptions import InvalidJsonError


class TestStreamJsonProcessor:
    """Tests for StreamJsonProcessor."""

    def test_simple_object_in_array(self):
        """Test processing a simple object in an array."""
        input_data = '[{"name": "John", "email": "john@example.com"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["name"] == "John"
        assert result[0]["email"] == "***REDACTED***"

    def test_multiple_objects_in_array(self):
        """Test processing multiple objects in an array."""
        input_data = '[{"name": "John", "ssn": "123-45-6789"}, {"name": "Jane", "ssn": "987-65-4321"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["ssn"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert len(result) == 2
        assert result[0]["name"] == "John"
        assert result[0]["ssn"] == "***REDACTED***"
        assert result[1]["name"] == "Jane"
        assert result[1]["ssn"] == "***REDACTED***"

    def test_nested_objects(self):
        """Test processing nested objects."""
        input_data = '[{"user": {"name": "John", "email": "john@example.com"}}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["user"]["name"] == "John"
        assert result[0]["user"]["email"] == "***REDACTED***"

    def test_nested_arrays(self):
        """Test processing nested arrays."""
        input_data = (
            '[{"name": "John", "emails": ["john@example.com", "john2@example.com"]}]'
        )
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["emails"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["name"] == "John"
        assert result[0]["emails"] == "***REDACTED***"

    def test_hash_redactor(self):
        """Test using HashRedactor instead of MaskRedactor."""
        input_data = '[{"name": "John", "password": "secret123"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["password"])
        redactor = HashRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["name"] == "John"
        assert len(result[0]["password"]) == 64  # SHA-256 hash length
        assert result[0]["password"] != "secret123"

    def test_no_sensitive_keys(self):
        """Test processing when no sensitive keys are present."""
        input_data = '[{"name": "John", "age": 30}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email", "password"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["name"] == "John"
        assert result[0]["age"] == 30

    def test_empty_array(self):
        """Test processing an empty array."""
        input_data = "[]"
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result == []

    def test_multiple_sensitive_keys(self):
        """Test redacting multiple sensitive keys."""
        input_data = '[{"name": "John", "email": "john@example.com", "ssn": "123-45-6789", "password": "secret"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email", "ssn", "password"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["name"] == "John"
        assert result[0]["email"] == "***REDACTED***"
        assert result[0]["ssn"] == "***REDACTED***"
        assert result[0]["password"] == "***REDACTED***"

    def test_case_insensitive_matching(self):
        """Test that key matching is case-insensitive."""
        input_data = '[{"Email": "john@example.com", "EMAIL": "test@example.com"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["Email"] == "***REDACTED***"
        assert result[0]["EMAIL"] == "***REDACTED***"

    def test_invalid_json(self):
        """Test handling of invalid JSON."""
        input_data = '{"invalid json'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        with pytest.raises(InvalidJsonError):
            processor.execute(input_stream, output_stream)

    def test_deeply_nested_structure(self):
        """Test processing deeply nested structures."""
        input_data = (
            '[{"level1": {"level2": {"level3": {"email": "deep@example.com"}}}}]'
        )
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["level1"]["level2"]["level3"]["email"] == "***REDACTED***"

    def test_mixed_types_in_array(self):
        """Test processing arrays with mixed types."""
        input_data = '[{"type": "user", "data": [1, "string", true, null, {"email": "test@example.com"}]}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["data"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        result = json.loads(output)

        assert result[0]["type"] == "user"
        assert result[0]["data"] == "***REDACTED***"

    def test_custom_indent(self):
        """Test custom indentation."""
        input_data = '[{"name": "John"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        matcher = SimpleKeyMatcher(["email"])
        redactor = MaskRedactor()
        processor = StreamJsonProcessor(redactor, matcher, indent=4)

        processor.execute(input_stream, output_stream)

        output = output_stream.getvalue()
        # Check that indentation is 4 spaces
        assert "    {" in output or '    "name"' in output
