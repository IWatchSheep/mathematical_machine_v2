"""``python -m project10_full_machine plan|machine ...``. See ``command``."""

import sys

from project10_full_machine.command import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
