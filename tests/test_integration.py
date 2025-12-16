import io
import json
import pytest
import tempfile
import os
from json_redactor.cli import main


class TestIntegration:
    """Integration tests for the entire application."""

    def test_end_to_end_with_keys(self, monkeypatch, capsys):
        """Test complete flow with --keys argument."""
        input_data = (
            '[{"name": "John", "email": "john@example.com", "ssn": "123-45-6789"}]'
        )

        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            # Run the CLI
            exit_code = main([temp_file, "--keys", "email,ssn"])

            assert exit_code == 0

            captured = capsys.readouterr()
            output = json.loads(captured.out)

            assert output[0]["name"] == "John"
            assert output[0]["email"] == "***REDACTED***"
            assert output[0]["ssn"] == "***REDACTED***"
        finally:
            os.unlink(temp_file)

    def test_end_to_end_with_key_file(self, monkeypatch, capsys):
        """Test complete flow with --key-file argument."""
        input_data = (
            '[{"name": "John", "email": "john@example.com", "password": "secret"}]'
        )

        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            input_file = f.name

        # Create temporary key file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("email\npassword\n")
            key_file = f.name

        try:
            # Run the CLI
            exit_code = main([input_file, "--key-file", key_file])

            assert exit_code == 0

            captured = capsys.readouterr()
            output = json.loads(captured.out)

            assert output[0]["name"] == "John"
            assert output[0]["email"] == "***REDACTED***"
            assert output[0]["password"] == "***REDACTED***"
        finally:
            os.unlink(input_file)
            os.unlink(key_file)

    def test_end_to_end_with_regex(self, monkeypatch, capsys):
        """Test complete flow with --keys-regex argument."""
        input_data = '[{"name": "John", "user_email": "john@example.com", "admin_email": "admin@example.com"}]'

        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            # Run the CLI
            exit_code = main([temp_file, "--keys-regex", ".*email.*"])

            assert exit_code == 0

            captured = capsys.readouterr()
            output = json.loads(captured.out)

            assert output[0]["name"] == "John"
            assert output[0]["user_email"] == "***REDACTED***"
            assert output[0]["admin_email"] == "***REDACTED***"
        finally:
            os.unlink(temp_file)

    def test_end_to_end_with_hash(self, monkeypatch, capsys):
        """Test complete flow with --hash flag."""
        input_data = '[{"name": "John", "password": "secret123"}]'

        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            # Run the CLI
            exit_code = main([temp_file, "--keys", "password", "--hash"])

            assert exit_code == 0

            captured = capsys.readouterr()
            output = json.loads(captured.out)

            assert output[0]["name"] == "John"
            assert len(output[0]["password"]) == 64  # SHA-256 hash
            assert output[0]["password"] != "secret123"
            assert "***REDACTED***" not in captured.out
        finally:
            os.unlink(temp_file)

    def test_end_to_end_stdin(self, monkeypatch, capsys):
        """Test reading from stdin."""
        input_data = '[{"name": "John", "email": "john@example.com"}]'

        # Mock stdin
        monkeypatch.setattr("sys.stdin", io.StringIO(input_data))

        # Run the CLI (no input file provided)
        exit_code = main(["--keys", "email"])

        assert exit_code == 0

        captured = capsys.readouterr()
        output = json.loads(captured.out)

        assert output[0]["name"] == "John"
        assert output[0]["email"] == "***REDACTED***"

    def test_error_no_keys_provided(self, capsys):
        """Test error when no keys are provided."""
        input_data = '[{"name": "John"}]'

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            exit_code = main([temp_file])

            assert exit_code == 4  # InvalidArgumentError exit code

            captured = capsys.readouterr()
            assert "At least one of" in captured.err
        finally:
            os.unlink(temp_file)

    def test_error_invalid_json(self, capsys):
        """Test error with invalid JSON input."""
        input_data = '{"invalid json'

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            exit_code = main([temp_file, "--keys", "email"])

            assert exit_code == 2  # InvalidJsonError exit code

            captured = capsys.readouterr()
            assert "Invalid JSON" in captured.err
        finally:
            os.unlink(temp_file)

    def test_nested_complex_structure(self, monkeypatch, capsys):
        """Test with a complex nested structure."""
        input_data = """[
            {
                "user": {
                    "name": "John",
                    "contact": {
                        "email": "john@example.com",
                        "phone": "555-1234"
                    }
                },
                "accounts": [
                    {"type": "checking", "ssn": "123-45-6789"},
                    {"type": "savings", "ssn": "987-65-4321"}
                ]
            }
        ]"""

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            exit_code = main([temp_file, "--keys", "email,ssn"])

            assert exit_code == 0

            captured = capsys.readouterr()
            output = json.loads(captured.out)

            assert output[0]["user"]["name"] == "John"
            assert output[0]["user"]["contact"]["email"] == "***REDACTED***"
            assert output[0]["user"]["contact"]["phone"] == "555-1234"
            assert output[0]["accounts"][0]["ssn"] == "***REDACTED***"
            assert output[0]["accounts"][1]["ssn"] == "***REDACTED***"
        finally:
            os.unlink(temp_file)

    def test_multiple_objects_array(self, monkeypatch, capsys):
        """Test with multiple objects in array."""
        input_data = """[
            {"name": "Alice", "email": "alice@example.com"},
            {"name": "Bob", "email": "bob@example.com"},
            {"name": "Charlie", "email": "charlie@example.com"}
        ]"""

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            exit_code = main([temp_file, "--keys", "email"])

            assert exit_code == 0

            captured = capsys.readouterr()
            output = json.loads(captured.out)

            assert len(output) == 3
            assert all(obj["email"] == "***REDACTED***" for obj in output)
            assert output[0]["name"] == "Alice"
            assert output[1]["name"] == "Bob"
            assert output[2]["name"] == "Charlie"
        finally:
            os.unlink(temp_file)

    def test_combining_keys_and_regex(self, monkeypatch, capsys):
        """Test combining --keys and --keys-regex."""
        input_data = """[
            {
                "name": "John",
                "password": "secret",
                "user_email": "john@example.com",
                "admin_email": "admin@example.com"
            }
        ]"""

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            f.write(input_data)
            temp_file = f.name

        try:
            exit_code = main(
                [temp_file, "--keys", "password", "--keys-regex", ".*email.*"]
            )

            assert exit_code == 0

            captured = capsys.readouterr()
            output = json.loads(captured.out)

            assert output[0]["name"] == "John"
            assert output[0]["password"] == "***REDACTED***"
            assert output[0]["user_email"] == "***REDACTED***"
            assert output[0]["admin_email"] == "***REDACTED***"
        finally:
            os.unlink(temp_file)
