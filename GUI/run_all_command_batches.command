#!/usr/bin/env bash
# Double-click this file on macOS, or run it on Ubuntu, to run every batch.

set -u
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if command -v python3 >/dev/null 2>&1; then
    PYTHON_COMMAND=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON_COMMAND=python
else
    echo "Python 3 was not found. Install Python 3 and try again." >&2
    if [ -t 0 ]; then read -r -p "Press Enter to close..."; fi
    exit 1
fi

"$PYTHON_COMMAND" batch_command_runner.py --run-all
EXIT_CODE=$?

if [ "$EXIT_CODE" -ne 0 ] && [ -t 0 ]; then
    read -r -p "A command failed. Press Enter to close..."
fi
exit "$EXIT_CODE"
