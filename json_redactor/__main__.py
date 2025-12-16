"""
Entry point for running the package as a module.

Usage: python -m json_redactor [args]
"""

import sys
from json_redactor.cli import main

if __name__ == "__main__":
    sys.exit(main())
