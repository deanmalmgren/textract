"""Command-line application."""

import sys
import warnings

from textract import process
from textract.cli import get_parser
from textract.colors import red, yellow
from textract.exceptions import CommandLineError, TextractWarning


# extract text
def main() -> None:
    """Interpret the command-line arguments, process the document and
    raise errors accordingly (with traceback surpressed).
    """
    parser = get_parser()
    args = parser.parse_args()
    options = vars(args)
    destination = options.pop("output")
    # argparse's own slot for --option, which stores each KEYWORD separately
    options.pop("option")
    with warnings.catch_warnings():
        show = warnings.showwarning

        def show_plainly(message, category, *rest, **extra):
            if issubclass(category, TextractWarning):
                sys.stderr.write(yellow(f"Warning: {message}") + "\n")
            else:
                show(message, category, *rest, **extra)

        warnings.showwarning = show_plainly
        try:
            output = process(**options)
        except CommandLineError as ex:
            sys.stderr.write(red(ex) + "\n")
            sys.exit(1)
    destination.write(output)
