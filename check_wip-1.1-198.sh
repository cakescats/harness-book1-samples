#!/usr/bin/env bash
set -euo pipefail

active_count=$(jq '
  [.features[] | select(.state == "active")]
  | length
' feature-list.json)

if [ "$active_count" -gt 1 ]; then
    echo "ERROR: WIP limit exceeded: $active_count active features"
    echo "Only one feature may be active at a time."
    exit 1
fi

echo "WIP=1 check passed: $active_count active feature"
