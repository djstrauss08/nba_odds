#!/bin/bash
# Simple wrapper script to run the NBA odds fetcher
# Useful for cron jobs and manual execution

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the script directory
cd "$SCRIPT_DIR"

# Run the fetcher
python3 nba_odds_fetcher.py

# Exit with the same status code as the Python script
exit $?

