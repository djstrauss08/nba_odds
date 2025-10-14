#!/bin/bash
# Quick deployment script - updates files on existing droplet deployment
# Use this after initial deployment to push changes

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check if deployment config exists
CONFIG_FILE=".deploy_config"

if [ -f "$CONFIG_FILE" ]; then
    source "$CONFIG_FILE"
    echo ""
    echo -e "${BLUE}Using saved deployment configuration:${NC}"
    echo "  Droplet: $SSH_USER@$DROPLET_IP"
    echo "  Directory: $DEPLOY_DIR"
    echo ""
else
    # First time setup
    read -p "Droplet IP: " DROPLET_IP
    read -p "SSH user (default: root): " SSH_USER
    SSH_USER=${SSH_USER:-root}
    read -p "Deploy directory (default: /opt/nba-odds): " DEPLOY_DIR
    DEPLOY_DIR=${DEPLOY_DIR:-/opt/nba-odds}
    
    # Save configuration
    echo "DROPLET_IP=$DROPLET_IP" > "$CONFIG_FILE"
    echo "SSH_USER=$SSH_USER" >> "$CONFIG_FILE"
    echo "DEPLOY_DIR=$DEPLOY_DIR" >> "$CONFIG_FILE"
    echo ""
    echo -e "${GREEN}Configuration saved to $CONFIG_FILE${NC}"
    echo ""
fi

# Copy Python scripts
echo -e "${BLUE}Updating Python scripts...${NC}"
scp nba_odds_fetcher.py "$SSH_USER@$DROPLET_IP:$DEPLOY_DIR/"
[ -f run_once.py ] && scp run_once.py "$SSH_USER@$DROPLET_IP:$DEPLOY_DIR/"
[ -f status.py ] && scp status.py "$SSH_USER@$DROPLET_IP:$DEPLOY_DIR/"

# Update config if changed
echo -e "${BLUE}Updating configuration...${NC}"
scp config.json "$SSH_USER@$DROPLET_IP:$DEPLOY_DIR/"

echo ""
echo -e "${GREEN}✅ Deployment updated successfully!${NC}"
echo ""
echo "The updated files are now live on your droplet."
echo ""

