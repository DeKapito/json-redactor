import io
import pytest
import tempfile
import os
from json_redactor.cli import (
    create_parser,
    validate_args,
    parse_keys,
    parse_key_file,
    run,
)
from json_redactor.exceptions import InvalidArgumentError


class TestCreateParser:
    """Tests for create_parser function."""

    def test_parser_creation(self):
        parser = create_parser()
        assert parser.prog == "json-redactor"

    def test_input_file_optional(self):
        parser = create_parser()
        args = parser.parse_args(["--keys", "email"])
        assert args.input_file is None

    def test_input_file_provided(self):
        parser = create_parser()
        args = parser.parse_args(["test.json", "--keys", "email"])
        assert args.input_file == "test.json"

    def test_keys_argument(self):
        parser = create_parser()
        args = parser.parse_args(["--keys", "email,password"])
        assert args.keys == "email,password"

    def test_key_file_argument(self):
        parser = create_parser()
        args = parser.parse_args(["--key-file", "keys.txt"])
        assert args.key_file == "keys.txt"

    def test_keys_regex_argument(self):
        parser = create_parser()
        args = parser.parse_args(["--keys-regex", ".*email.*"])
        assert args.keys_regex == ".*email.*"

    def test_hash_flag(self):
        parser = create_parser()
        args = parser.parse_args(["--keys", "email", "--hash"])
        assert args.hash is True

    def test_mask_flag(self):
        parser = create_parser()
        args = parser.parse_args(["--keys", "email", "--mask"])
        assert args.mask is True

    def test_mutually_exclusive_hash_mask(self):
        """Hash and mask should be mutually exclusive."""
        parser = create_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["--keys", "email", "--hash", "--mask"])


class TestValidateArgs:
    """Tests for validate_args function."""

    def test_valid_with_keys(self):
        parser = create_parser()
        args = parser.parse_args(["--keys", "email"])
        validate_args(args)  # Should not raise

    def test_valid_with_key_file(self):
        parser = create_parser()
        args = parser.parse_args(["--key-file", "keys.txt"])
        validate_args(args)  # Should not raise

    def test_valid_with_keys_regex(self):
        parser = create_parser()
        args = parser.parse_args(["--keys-regex", ".*email.*"])
        validate_args(args)  # Should not raise

    def test_invalid_no_keys(self):
        parser = create_parser()
        args = parser.parse_args([])
        with pytest.raises(InvalidArgumentError, match="At least one of"):
            validate_args(args)


class TestParseKeys:
    """Tests for parse_keys function."""

    def test_single_key(self):
        result = parse_keys("email")
        assert result == ["email"]

    def test_multiple_keys(self):
        result = parse_keys("email,password,ssn")
        assert result == ["email", "password", "ssn"]

    def test_keys_with_spaces(self):
        result = parse_keys("email, password , ssn")
        assert result == ["email", "password", "ssn"]

    def test_empty_string(self):
        result = parse_keys("")
        assert result == []

    def test_trailing_comma(self):
        result = parse_keys("email,password,")
        assert result == ["email", "password"]

    def test_multiple_commas(self):
        result = parse_keys("email,,password")
        assert result == ["email", "password"]


class TestParseKeyFile:
    """Tests for parse_key_file function."""

    def test_valid_file(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("email\n")
            f.write("password\n")
            f.write("ssn\n")
            temp_file = f.name

        try:
            result = parse_key_file(temp_file)
            assert result == ["email", "password", "ssn"]
        finally:
            os.unlink(temp_file)

    def test_file_with_empty_lines(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("email\n")
            f.write("\n")
            f.write("password\n")
            f.write("  \n")
            f.write("ssn\n")
            temp_file = f.name

        try:
            result = parse_key_file(temp_file)
            assert result == ["email", "password", "ssn"]
        finally:
            os.unlink(temp_file)

    def test_file_with_whitespace(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("  email  \n")
            f.write(" password\n")
            f.write("ssn \n")
            temp_file = f.name

        try:
            result = parse_key_file(temp_file)
            assert result == ["email", "password", "ssn"]
        finally:
            os.unlink(temp_file)

    def test_nonexistent_file(self):
        with pytest.raises(InvalidArgumentError, match="not found"):
            parse_key_file("/nonexistent/file.txt")

    def test_empty_file(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            temp_file = f.name

        try:
            result = parse_key_file(temp_file)
            assert result == []
        finally:
            os.unlink(temp_file)


class TestRun:
    """Tests for run function."""

    def test_run_with_mask_redactor(self):
        input_data = '[{"name": "John", "email": "john@example.com"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        run(input_stream, output_stream, ["email"], [], use_hash=False)

        output = output_stream.getvalue()
        assert "***REDACTED***" in output
        assert "john@example.com" not in output

    def test_run_with_hash_redactor(self):
        input_data = '[{"name": "John", "email": "john@example.com"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        run(input_stream, output_stream, ["email"], [], use_hash=True)

        output = output_stream.getvalue()
        assert "***REDACTED***" not in output
        assert "john@example.com" not in output
        # Output should contain a hash (64 hex characters, possibly with quotes)
        # Strip quotes from words before checking
        assert any(
            len(word.strip('"')) == 64
            and all(c in "0123456789abcdef" for c in word.strip('"'))
            for word in output.split()
        )

    def test_run_with_regex_patterns(self):
        input_data = '[{"name": "John", "user_email": "john@example.com"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        run(input_stream, output_stream, [], [r".*email.*"], use_hash=False)

        output = output_stream.getvalue()
        assert "***REDACTED***" in output
        assert "john@example.com" not in output

    def test_run_with_keys_and_patterns(self):
        input_data = (
            '[{"name": "John", "email": "john@example.com", "user_ssn": "123-45-6789"}]'
        )
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        run(input_stream, output_stream, ["email"], [r".*ssn.*"], use_hash=False)

        output = output_stream.getvalue()
        assert output.count("***REDACTED***") == 2
        assert "john@example.com" not in output
        assert "123-45-6789" not in output

    def test_run_preserves_structure(self):
        input_data = '[{"name": "John", "age": 30, "email": "john@example.com"}]'
        input_stream = io.StringIO(input_data)
        output_stream = io.StringIO()

        run(input_stream, output_stream, ["email"], [], use_hash=False)

        output = output_stream.getvalue()
        assert "John" in output
        assert "30" in output
        assert "***REDACTED***" in output
