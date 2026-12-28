#!/usr/bin/env sh
# ENERGY-008 Green Methanol - macOS / Linux launcher:  sh run_mac_linux.sh
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then python3 pre_run.py "$@"; else python pre_run.py "$@"; fi
