from argparse import ArgumentParser, Namespace
import sys
from typing import List, Optional, TextIO, Union

from json_redactor.exceptions import InvalidArgumentError, JsonRedactorError
from json_redactor.matchers import create_matcher
from json_redactor.processors import StreamJsonProcessor
from json_redactor.redactors import HashRedactor, MaskRedactor


def create_parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="json-redactor",
        description=(
            "Small command-line tool that redacts or hashes sensitive data inside an arbitrarily "
            "nested JSON document while preserving the document's structure and formatting."
        ),
        # formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "input_file",
        nargs="?",
        type=str,
        help="JSON file to process (reads from stdin if not provided)",
    )

    key_group = parser.add_argument_group("sensitive keys")
    key_group.add_argument(
        "--keys",
        type=str,
        help="Comma-separated list of sensitive key names (case-insensitive)",
    )
    key_group.add_argument(
        "--key-file",
        type=str,
        help="File containing sensitive key names (one per line)",
    )
    key_group.add_argument(
        "--keys-regex",
        type=str,
        help="Comma-separated list of regex patterns for key matching",
    )

    # Redaction mode (mutually exclusive)
    mode_group = parser.add_argument_group("redaction mode")
    mode_exclusive = mode_group.add_mutually_exclusive_group()
    mode_exclusive.add_argument(
        "--mask",
        action="store_true",
        default=True,
        help='Replace sensitive values with "***REDACTED***" (default)',
    )
    mode_exclusive.add_argument(
        "--hash",
        action="store_true",
        help="Replace sensitive values with their SHA-256 hash",
    )

    return parser


def validate_args(args: Namespace) -> None:
    # At least one key specification must be provided
    if not (args.keys or args.key_file or args.keys_regex):
        raise InvalidArgumentError(
            "At least one of --keys, --key-file, or --keys-regex must be provided"
        )


def parse_keys(keys_string: str) -> list[str]:
    return [k.strip() for k in keys_string.split(",") if k.strip()]


def parse_key_file(key_file: str) -> list[str]:
    try:
        with open(key_file, "r") as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        raise InvalidArgumentError(f"Key file '{key_file}' not found")
    except Exception as e:
        raise InvalidArgumentError(f"Error reading key file '{key_file}': {e}")


def run(
    input_stream: TextIO,
    output_stream: TextIO,
    keys: list[str] | None,
    keys_regex: list[str] | None,
    use_hash: bool,
) -> None:
    matcher = create_matcher(keys, keys_regex)

    if use_hash:
        redactor = HashRedactor()
    else:
        redactor = MaskRedactor()

    processor = StreamJsonProcessor(redactor, matcher)
    processor.execute(input_stream, output_stream)


def main(args: Optional[List[str]] = None) -> int:
    parser = create_parser()
    parsed_args = parser.parse_args(args)

    try:
        validate_args(parsed_args)

        keys = []
        if parsed_args.keys:
            keys.extend(parse_keys(parsed_args.keys))
        if parsed_args.key_file:
            keys.extend(parse_key_file(parsed_args.key_file))

        regex_patterns = []
        if parsed_args.keys_regex:
            regex_patterns.extend(parse_keys(parsed_args.keys_regex))

        output_stream = sys.stdout
        input_stream = sys.stdin
        if parsed_args.input_file:
            input_stream = open(parsed_args.input_file, "r")

        run(
            input_stream,
            output_stream,
            keys,
            regex_patterns,
            parsed_args.hash,
        )

        return 0

    except JsonRedactorError as e:
        print(f"Error: {e}", file=sys.stderr)
        return e.exit_code

    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        return 130

    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
