# JSON Redactor

A small command-line tool that redacts or hashes sensitive data inside arbitrarily nested JSON documents while preserving the document's structure and formatting.

## Features

- 🔒 **Redact sensitive data** - Mask sensitive values with `***REDACTED***`
- 🔐 **Hash sensitive data** - Replace values with SHA-256 hashes for consistency
- 🎯 **Flexible key matching** - Match keys by name, regex patterns, or both

## Quick Start

Run the tool directly with `uv`:

```bash
# Clone the repository
git clone https://github.com/yourusername/json-redactor.git
cd json-redactor

# Run with uv (no installation needed)
uv run python -m json_redactor examples/people.json --keys email
```

### Basic Usage

Activate venv
```bash
source .venv/bin/activate
```

Redact email addresses from a JSON file:

```bash
python -m json_redactor examples/people.json --keys email
```

### Reading from stdin

```bash
cat examples/people.json | python -m json_redactor --keys email,password,ssn
```

### Using a key file

Create a file `sensitive_keys.txt`:
```
email
password
ssn
credit_card
```

Then run:
```bash
python -m json_redactor examples/people.json --key-file examples/sensitive_keys.txt
```
