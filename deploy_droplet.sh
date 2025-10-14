#!/bin/bash
# Deploy NBA Odds Fetcher to DigitalOcean Droplet
# This script automates the deployment process

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo "🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀"
echo "  NBA ODDS FETCHER - DROPLET DEPLOYMENT"
echo "🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀🏀"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${RED}Error: .env file not found${NC}"
    echo "Run 'python3 setup.py' first to configure your API keys"
    exit 1
fi

# Get droplet information
echo -e "${BLUE}Enter your DigitalOcean Droplet information:${NC}"
echo ""
read -p "Droplet IP address: " DROPLET_IP
read -p "SSH user (default: root): " SSH_USER
SSH_USER=${SSH_USER:-root}

echo ""
read -p "Deployment directory on droplet (default: /opt/nba-odds): " DEPLOY_DIR
DEPLOY_DIR=${DEPLOY_DIR:-/opt/nba-odds}

echo ""
echo -e "${YELLOW}Deployment Summary:${NC}"
echo "  Droplet: $SSH_USER@$DROPLET_IP"
echo "  Directory: $DEPLOY_DIR"
echo ""

read -p "Continue with deployment? (y/n): " confirm

if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
    echo "Deployment cancelled"
    exit 0
fi

# Test SSH connection
echo ""
echo -e "${BLUE}Testing SSH connection...${NC}"
if ! ssh -o ConnectTimeout=5 "$SSH_USER@$DROPLET_IP" "echo 'Connection successful'" > /dev/null 2>&1; then
    echo -e "${RED}Error: Cannot connect to droplet${NC}"
    echo "Make sure:"
    echo "  1. The IP address is correct"
    echo "  2. SSH keys are configured"
    echo "  3. The droplet is running"
    exit 1
fi
echo -e "${GREEN}✅ SSH connection successful${NC}"

# Create deployment directory
echo ""
echo -e "${BLUE}Creating deployment directory...${NC}"
ssh "$SSH_USER@$DROPLET_IP" "mkdir -p $DEPLOY_DIR"

# Copy files
echo ""
echo -e "${BLUE}Copying files to droplet...${NC}"

# Files to copy
FILES=(
    "nba_odds_fetcher.py"
    "config.json"
    "requirements.txt"
    ".env"
    "run_fetcher.sh"
    "install_cron.sh"
    "run_once.py"
    "status.py"
    "test_spaces.py"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  Copying $file..."
        scp "$file" "$SSH_USER@$DROPLET_IP:$DEPLOY_DIR/"
    else
        echo -e "  ${YELLOW}⚠️  $file not found, skipping${NC}"
    fi
done

# Make scripts executable
echo ""
echo -e "${BLUE}Setting file permissions...${NC}"
ssh "$SSH_USER@$DROPLET_IP" "chmod +x $DEPLOY_DIR/*.sh $DEPLOY_DIR/*.py"

# Install Python dependencies on droplet
echo ""
echo -e "${BLUE}Installing Python dependencies on droplet...${NC}"
ssh "$SSH_USER@$DROPLET_IP" << EOF
    cd $DEPLOY_DIR
    
    # Check if Python 3 is installed
    if ! command -v python3 &> /dev/null; then
        echo "Python 3 not found, installing..."
        apt-get update
        apt-get install -y python3 python3-pip
    fi
    
    # Install dependencies
    pip3 install -r requirements.txt
    
    echo ""
    echo "✅ Dependencies installed"
EOF

# Test the installation
echo ""
echo -e "${BLUE}Testing installation on droplet...${NC}"
ssh "$SSH_USER@$DROPLET_IP" "cd $DEPLOY_DIR && python3 test_spaces.py"

# Ask about cron setup
echo ""
read -p "Would you like to set up a cron job now? (y/n): " setup_cron

if [ "$setup_cron" = "y" ] || [ "$setup_cron" = "Y" ]; then
    ssh -t "$SSH_USER@$DROPLET_IP" "cd $DEPLOY_DIR && bash install_cron.sh"
fi

# Run once to test
echo ""
read -p "Would you like to run the fetcher once to test? (y/n): " run_test

if [ "$run_test" = "y" ] || [ "$run_test" = "Y" ]; then
    echo ""
    echo -e "${BLUE}Running fetcher...${NC}"
    ssh "$SSH_USER@$DROPLET_IP" "cd $DEPLOY_DIR && python3 run_once.py"
fi

# Summary
echo ""
echo "=" * 60
echo -e "${GREEN}✅ DEPLOYMENT COMPLETE!${NC}"
echo "=" * 60
echo ""
echo "Your NBA odds fetcher is now running on:"
echo "  $SSH_USER@$DROPLET_IP:$DEPLOY_DIR"
echo ""
echo "Useful commands (run on droplet):"
echo "  SSH to droplet:      ssh $SSH_USER@$DROPLET_IP"
echo "  Check status:        cd $DEPLOY_DIR && python3 status.py"
echo "  View logs:           cd $DEPLOY_DIR && tail -f nba_odds_fetcher.log"
echo "  Manual run:          cd $DEPLOY_DIR && python3 nba_odds_fetcher.py"
echo "  Check cron:          crontab -l"
echo ""

