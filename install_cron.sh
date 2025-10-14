#!/bin/bash
# Install cron job for NBA Odds Fetcher
# This script helps set up automated fetching

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo ""
echo "🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀"
echo "  NBA ODDS FETCHER - CRON INSTALLATION"
echo "🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀"
echo ""

# Get current directory
CURRENT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_PATH=$(which python3)

echo -e "${GREEN}Current directory:${NC} $CURRENT_DIR"
echo -e "${GREEN}Python path:${NC} $PYTHON_PATH"
echo ""

# Check if Python script exists
if [ ! -f "$CURRENT_DIR/nba_odds_fetcher.py" ]; then
    echo -e "${RED}Error: nba_odds_fetcher.py not found in $CURRENT_DIR${NC}"
    exit 1
fi

# Present options
echo "Select update frequency:"
echo "  1) Every 5 minutes (recommended during games)"
echo "  2) Every 10 minutes"
echo "  3) Every 15 minutes"
echo "  4) Every 30 minutes"
echo "  5) Every hour"
echo "  6) Custom cron expression"
echo "  7) View current crontab"
echo "  8) Remove NBA odds cron job"
echo ""

read -p "Enter your choice (1-8): " choice

case $choice in
    1)
        CRON_SCHEDULE="*/5 * * * *"
        DESCRIPTION="every 5 minutes"
        ;;
    2)
        CRON_SCHEDULE="*/10 * * * *"
        DESCRIPTION="every 10 minutes"
        ;;
    3)
        CRON_SCHEDULE="*/15 * * * *"
        DESCRIPTION="every 15 minutes"
        ;;
    4)
        CRON_SCHEDULE="*/30 * * * *"
        DESCRIPTION="every 30 minutes"
        ;;
    5)
        CRON_SCHEDULE="0 * * * *"
        DESCRIPTION="every hour"
        ;;
    6)
        echo ""
        echo "Enter custom cron expression (e.g., '*/5 * * * *' for every 5 minutes):"
        echo "Format: minute hour day month weekday"
        read -p "> " CRON_SCHEDULE
        DESCRIPTION="custom schedule: $CRON_SCHEDULE"
        ;;
    7)
        echo ""
        echo "Current crontab:"
        echo "----------------------------------------"
        crontab -l 2>/dev/null || echo "(No crontab set)"
        echo "----------------------------------------"
        exit 0
        ;;
    8)
        echo ""
        echo "Removing NBA odds cron jobs..."
        # Remove lines containing nba_odds_fetcher
        crontab -l 2>/dev/null | grep -v "nba_odds_fetcher" | crontab - 2>/dev/null
        echo -e "${GREEN}✅ NBA odds cron jobs removed${NC}"
        echo ""
        echo "Remaining crontab:"
        crontab -l 2>/dev/null || echo "(No crontab set)"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

# Build the cron job command
CRON_COMMAND="cd $CURRENT_DIR && $PYTHON_PATH nba_odds_fetcher.py >> $CURRENT_DIR/cron.log 2>&1"
CRON_LINE="$CRON_SCHEDULE $CRON_COMMAND"

echo ""
echo "The following cron job will be installed:"
echo "----------------------------------------"
echo "$CRON_LINE"
echo "----------------------------------------"
echo -e "${YELLOW}This will run the NBA odds fetcher $DESCRIPTION${NC}"
echo ""

read -p "Continue? (y/n): " confirm

if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
    echo "Installation cancelled"
    exit 0
fi

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "nba_odds_fetcher"; then
    echo ""
    echo -e "${YELLOW}⚠️  NBA odds cron job already exists${NC}"
    read -p "Remove existing job(s) and add new one? (y/n): " replace
    
    if [ "$replace" = "y" ] || [ "$replace" = "Y" ]; then
        # Remove existing NBA odds cron jobs
        crontab -l 2>/dev/null | grep -v "nba_odds_fetcher" | crontab - 2>/dev/null
        echo "Existing jobs removed"
    else
        echo "Installation cancelled"
        exit 0
    fi
fi

# Add the new cron job
(crontab -l 2>/dev/null; echo "$CRON_LINE") | crontab -

echo ""
echo -e "${GREEN}✅ Cron job installed successfully!${NC}"
echo ""
echo "Your NBA odds fetcher will now run $DESCRIPTION"
echo ""
echo "Useful commands:"
echo "  View crontab:        crontab -l"
echo "  Edit crontab:        crontab -e"
echo "  Remove this job:     ./install_cron.sh (choose option 8)"
echo "  View logs:           tail -f $CURRENT_DIR/cron.log"
echo "  Test manually:       python3 nba_odds_fetcher.py"
echo ""
echo "Log file will be created at: $CURRENT_DIR/cron.log"
echo ""

