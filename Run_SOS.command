#!/bin/bash
cd "$(dirname "$0")" || exit 1
if ! python3 -c 'import sys;sys.exit(sys.version_info<(3,8))'; then
 echo "Install Python 3.8+ from https://www.python.org/downloads/macos/ then retry."
 read -r -p "Press Return to close."
 exit 1
fi
exec python3 studio.py
