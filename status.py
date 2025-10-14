#!/usr/bin/env python3
"""
Status checker for NBA Odds Fetcher
Displays current status, recent runs, and configuration
"""

import os
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def check_configuration():
    """Check configuration status"""
    print_section("CONFIGURATION")
    
    # Check .env file
    env_path = Path(".env")
    if env_path.exists():
        print("✅ .env file exists")
        
        api_key = os.getenv('ODDS_API_KEY')
        spaces_key = os.getenv('SPACES_ACCESS_KEY')
        spaces_secret = os.getenv('SPACES_SECRET_KEY')
        
        print(f"  API Key: {'✅ Set' if api_key else '❌ Missing'}")
        print(f"  Spaces Access Key: {'✅ Set' if spaces_key else '⚠️  Not set'}")
        print(f"  Spaces Secret Key: {'✅ Set' if spaces_secret else '⚠️  Not set'}")
    else:
        print("❌ .env file not found")
    
    # Check config.json
    config_path = Path("config.json")
    if config_path.exists():
        print("\n✅ config.json exists")
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            print(f"  Sport: {config['api']['sport']}")
            print(f"  Markets: {config['api']['markets']}")
            print(f"  Spaces Enabled: {config['spaces']['enabled']}")
            print(f"  Spaces Bucket: {config['spaces']['bucket_name']}")
        except Exception as e:
            print(f"❌ Error reading config.json: {e}")
    else:
        print("❌ config.json not found")


def check_output_files():
    """Check output file status"""
    print_section("OUTPUT FILES")
    
    files = ['nba_odds.json', 'nba_odds.min.json', 'nba_odds_fetcher.log']
    
    for filename in files:
        filepath = Path(filename)
        if filepath.exists():
            size = filepath.stat().st_size
            modified = datetime.fromtimestamp(filepath.stat().st_mtime)
            age = datetime.now() - modified
            
            print(f"✅ {filename}")
            print(f"   Size: {size:,} bytes")
            print(f"   Last modified: {modified.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Age: {age.total_seconds() / 60:.1f} minutes")
            
            # Show game count for JSON files
            if filename.endswith('.json') and not filename.endswith('.min.json'):
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    print(f"   Games: {len(data)}")
                except:
                    pass
            
            print()
        else:
            print(f"❌ {filename} - Not found\n")


def check_recent_logs():
    """Check recent log entries"""
    print_section("RECENT LOG ENTRIES")
    
    log_path = Path("nba_odds_fetcher.log")
    if log_path.exists():
        try:
            with open(log_path, 'r') as f:
                lines = f.readlines()
            
            # Show last 15 lines
            recent_lines = lines[-15:] if len(lines) > 15 else lines
            
            for line in recent_lines:
                line = line.strip()
                if 'ERROR' in line:
                    print(f"❌ {line}")
                elif 'WARNING' in line:
                    print(f"⚠️  {line}")
                elif 'Successfully' in line or 'Completed' in line:
                    print(f"✅ {line}")
                else:
                    print(f"   {line}")
        except Exception as e:
            print(f"❌ Error reading log file: {e}")
    else:
        print("⚠️  No log file found yet")


def check_cron_status():
    """Check if cron job is set up"""
    print_section("AUTOMATION STATUS")
    
    import subprocess
    
    try:
        result = subprocess.run(['crontab', '-l'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        
        if result.returncode == 0:
            cron_lines = result.stdout.strip().split('\n')
            nba_jobs = [line for line in cron_lines if 'nba_odds_fetcher' in line.lower()]
            
            if nba_jobs:
                print(f"✅ Found {len(nba_jobs)} cron job(s):")
                for job in nba_jobs:
                    if not job.startswith('#'):
                        print(f"   {job}")
            else:
                print("⚠️  No NBA odds cron jobs found")
                print("   See cron_examples.txt for setup instructions")
        else:
            print("⚠️  No crontab configured")
    except FileNotFoundError:
        print("⚠️  cron not available (might be running on Windows)")
    except subprocess.TimeoutExpired:
        print("⚠️  Timeout checking crontab")
    except Exception as e:
        print(f"⚠️  Could not check crontab: {e}")


def check_api_status():
    """Check API connection and quota"""
    print_section("API STATUS")
    
    api_key = os.getenv('ODDS_API_KEY')
    
    if not api_key:
        print("❌ No API key configured")
        return
    
    try:
        import requests
        
        # Make a test request to check remaining quota
        url = "https://api.the-odds-api.com/v4/sports/basketball_nba/odds"
        params = {
            'apiKey': api_key,
            'regions': 'us',
            'markets': 'h2h'
        }
        
        print("Checking API connection...")
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            print("✅ API connection successful")
            
            remaining = response.headers.get('x-requests-remaining')
            used = response.headers.get('x-requests-used')
            
            if remaining:
                print(f"   Requests remaining: {remaining}")
                print(f"   Requests used: {used}")
            
            data = response.json()
            print(f"   Current NBA games available: {len(data)}")
        else:
            print(f"❌ API request failed: {response.status_code}")
            print(f"   {response.text}")
    
    except Exception as e:
        print(f"❌ Error checking API: {e}")


def main():
    """Main status check"""
    print("\n" + "🏀" * 30)
    print("  NBA ODDS FETCHER - STATUS CHECK")
    print("🏀" * 30)
    
    check_configuration()
    check_output_files()
    check_recent_logs()
    check_api_status()
    check_cron_status()
    
    print("\n" + "=" * 60)
    print("  STATUS CHECK COMPLETE")
    print("=" * 60 + "\n")


if __name__ == '__main__':
    main()

