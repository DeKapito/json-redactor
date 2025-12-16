import json
import ijson
from typing import Any, TextIO
from json_redactor.exceptions import InvalidJsonError
from json_redactor.redactors import Redactor
from json_redactor.matchers import KeyMatcher


class StreamJsonProcessor:
    """
    Traverse JSON data and apply the chosen redactor.
    """

    def __init__(self, redactor: Redactor, matcher: KeyMatcher, indent: int = 2):
        self.redactor = redactor
        self.matcher = matcher
        self.indent = indent

    def _process_node(self, data: Any) -> Any:
        """Recursive helper to traverse and redact in-memory structures."""
        if isinstance(data, dict):
            return {
                k: (
                    self.redactor.redact(v)
                    if self.matcher.is_sensitive(k)
                    else self._process_node(v)
                )
                for k, v in data.items()
            }
        elif isinstance(data, list):
            return [self._process_node(item) for item in data]
        return data

    def _process_list_stream(self, input_io: TextIO, output_io: TextIO):
        output_io.write("[")

        # Generator that yields one object at a time from the file
        first = True
        for item in ijson.items(input_io, "item"):
            if not first:
                output_io.write(",")
            first = False

            clean_item = self._process_node(item)

            item_json = json.dumps(clean_item, indent=self.indent)

            # Indent each line of the item by the given indent to align it with [ and ]
            indented_lines = [
                (self.indent * " " + line) for line in item_json.split("\n")
            ]
            output_io.write("\n" + "\n".join(indented_lines))

        output_io.write("\n]\n")

    def execute(self, input_io: TextIO, output_io: TextIO):
        try:
            self._process_list_stream(input_io, output_io)
        except (json.JSONDecodeError, ijson.common.JSONError) as e:
            raise InvalidJsonError(f"Invalid JSON format: {e}")
