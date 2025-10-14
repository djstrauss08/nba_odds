#!/usr/bin/env python3
"""
Setup script for NBA Odds Fetcher
Guides user through initial configuration
"""

import os
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def install_requirements():
    """Install Python dependencies"""
    print_header("Installing Dependencies")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False


def create_env_file():
    """Create .env file with user's credentials"""
    print_header("API Configuration")
    
    env_path = Path(".env")
    
    # Check if .env already exists
    if env_path.exists():
        response = input(".env file already exists. Overwrite? (y/n): ").lower()
        if response != 'y':
            print("Skipping .env creation")
            return True
    
    print("\n📋 You'll need:")
    print("  1. The Odds API key (from https://the-odds-api.com)")
    print("  2. DigitalOcean Spaces credentials (optional)")
    
    # Get API key
    print("\n" + "-" * 60)
    api_key = input("Enter your Odds API key: ").strip()
    if not api_key:
        print("❌ API key is required")
        return False
    
    # Get Spaces credentials (optional)
    print("\n" + "-" * 60)
    print("DigitalOcean Spaces Configuration (optional - press Enter to skip)")
    spaces_key = input("Enter Spaces Access Key (or press Enter to skip): ").strip()
    spaces_secret = ""
    
    if spaces_key:
        spaces_secret = input("Enter Spaces Secret Key: ").strip()
    
    # Write .env file
    with open(env_path, 'w') as f:
        f.write(f"# The Odds API\n")
        f.write(f"ODDS_API_KEY={api_key}\n\n")
        
        if spaces_key and spaces_secret:
            f.write(f"# DigitalOcean Spaces\n")
            f.write(f"SPACES_ACCESS_KEY={spaces_key}\n")
            f.write(f"SPACES_SECRET_KEY={spaces_secret}\n")
        else:
            f.write(f"# DigitalOcean Spaces (not configured)\n")
            f.write(f"# SPACES_ACCESS_KEY=your_key_here\n")
            f.write(f"# SPACES_SECRET_KEY=your_secret_here\n")
    
    print("\n✅ .env file created successfully")
    return True


def configure_spaces():
    """Configure DigitalOcean Spaces in config.json"""
    print_header("DigitalOcean Spaces Configuration")
    
    import json
    
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    print("Current Spaces configuration:")
    print(f"  Enabled: {config['spaces']['enabled']}")
    print(f"  Bucket: {config['spaces']['bucket_name']}")
    print(f"  Region: {config['spaces']['region']}")
    
    print("\n" + "-" * 60)
    response = input("Update Spaces configuration? (y/n): ").lower()
    
    if response == 'y':
        bucket_name = input("Enter your Spaces bucket name: ").strip()
        if bucket_name:
            config['spaces']['bucket_name'] = bucket_name
        
        region = input("Enter your Spaces region (e.g., nyc3, sfo3) [nyc3]: ").strip() or "nyc3"
        config['spaces']['region'] = region
        
        enabled = input("Enable Spaces upload? (y/n) [y]: ").lower() or 'y'
        config['spaces']['enabled'] = enabled == 'y'
        
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
        
        print("✅ Spaces configuration updated")
    else:
        print("Keeping existing configuration")
    
    return True


def create_cron_examples():
    """Create example cron job configurations"""
    print_header("Cron Job Examples")
    
    current_dir = os.getcwd()
    python_path = sys.executable
    
    examples = f"""
# NBA Odds Fetcher - Cron Job Examples
# Edit your crontab with: crontab -e

# Every 5 minutes (recommended during games)
*/5 * * * * cd {current_dir} && {python_path} nba_odds_fetcher.py >> cron.log 2>&1

# Every 15 minutes (less frequent)
*/15 * * * * cd {current_dir} && {python_path} nba_odds_fetcher.py >> cron.log 2>&1

# Every hour (for off-season or testing)
0 * * * * cd {current_dir} && {python_path} nba_odds_fetcher.py >> cron.log 2>&1

# During NBA season (October-June), every 5 minutes from 4 PM to midnight ET
*/5 16-23 * 10-12,1-6 * cd {current_dir} && {python_path} nba_odds_fetcher.py >> cron.log 2>&1

# Note: Adjust the directory path and Python path as needed for your system
"""
    
    with open('cron_examples.txt', 'w') as f:
        f.write(examples)
    
    print("✅ Created cron_examples.txt with example cron jobs")
    print("\nTo set up automated updates:")
    print("  1. Run: crontab -e")
    print("  2. Add one of the examples from cron_examples.txt")
    print("  3. Save and exit")
    
    return True


def test_installation():
    """Test if everything is set up correctly"""
    print_header("Testing Installation")
    
    # Check if .env exists
    if not Path(".env").exists():
        print("❌ .env file not found")
        return False
    
    # Try importing required modules
    try:
        import requests
        import dotenv
        import boto3
        print("✅ All required Python packages are installed")
    except ImportError as e:
        print(f"❌ Missing Python package: {e}")
        return False
    
    # Check if API key is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('ODDS_API_KEY')
    if not api_key:
        print("❌ ODDS_API_KEY not found in .env file")
        return False
    
    print("✅ API key is configured")
    
    # Check config.json
    import json
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        print("✅ config.json is valid")
    except Exception as e:
        print(f"❌ Error reading config.json: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("  🎉 Setup completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("  1. Test the fetcher: python3 nba_odds_fetcher.py")
    print("  2. Set up a cron job (see cron_examples.txt)")
    print("  3. Monitor logs in nba_odds_fetcher.log")
    
    return True


def main():
    """Main setup flow"""
    print("\n" + "🏀" * 30)
    print("  NBA ODDS FETCHER - SETUP")
    print("🏀" * 30)
    
    # Step 1: Install requirements
    if not install_requirements():
        print("\n❌ Setup failed at dependency installation")
        return 1
    
    # Step 2: Create .env file
    if not create_env_file():
        print("\n❌ Setup failed at .env creation")
        return 1
    
    # Step 3: Configure Spaces
    if not configure_spaces():
        print("\n❌ Setup failed at Spaces configuration")
        return 1
    
    # Step 4: Create cron examples
    create_cron_examples()
    
    # Step 5: Test installation
    if not test_installation():
        print("\n⚠️  Setup completed with warnings")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

