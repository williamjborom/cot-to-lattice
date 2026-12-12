#!/usr/bin/env bash

# William J Borom
# "Wild Boar"
# 11DEC2026

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

source "$SCRIPT_DIR/.env"

echo "Testing Lattice connection..."
echo "Endpoint: $LATTICE_ENDPOINT"

curl \
    --silent \
    --show-error \
    --connect-timeout 10 \
    --max-time 30 \
    --output /dev/null \
    --write-out "\nHTTP Status: %{http_code}\nConnection Time: %{time_connect}s\nTotal Time: %{time_total}s\n" \
    "https://$LATTICE_ENDPOINT"