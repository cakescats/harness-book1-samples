#!/bin/bash
# init.sh – health-check и bootstrap перед началом работы
set -e

echo "Installing dependencies..."
make setup

echo "Running example test to verify test framework..."
pytest -k smoke -q

echo "Reading current state..."
cat progress.md
cat feature-list.json | jq '.features[] | select(.state != "passing")'

echo "Harness is ready. Pick exactly ONE not_started or active feature."
