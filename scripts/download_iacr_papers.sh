#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 scripts/sync_iacr_links.py
