#!/usr/bin/env bash
# A plain shell-script example: double-click it to run several commands directly.

set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "--- Echo example started ---"
echo "Hello from the batch command runner"
echo "Replace this text with your own command"
echo "--- Echo example finished successfully ---"

echo
echo "--- List files example started ---"
ls -la
echo "--- List files example finished successfully ---"
