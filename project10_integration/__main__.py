"""``python -m project10_integration machine ...``. See ``command``."""

import sys

from project10_integration.command import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
