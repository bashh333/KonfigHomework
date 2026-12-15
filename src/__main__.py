"""Read a configuration from stdin and write UTF-8 TOML."""

import argparse
import sys
from pathlib import Path

from .translator import translate


def main():
    """Parse command options and report input or file errors."""
    parser = argparse.ArgumentParser(description="Конфигурация → TOML")
    parser.add_argument(
        "-o", "--output", required=True, type=Path, help="Файл TOML"
    )
    options = parser.parse_args()
    try:
        result = translate(sys.stdin.buffer.read().decode("utf-8"))
        options.output.write_text(result, encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
