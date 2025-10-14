# NBA Odds Fetcher

A Python script that fetches NBA betting odds from sports betting APIs, calculates consensus averages across sportsbooks, and outputs structured JSON data. Includes automatic upload to DigitalOcean Spaces and scheduling capabilities.

## 🏀 Features

* **Secure API Integration**: Fetches odds from The Odds API with secure key management
* **Consensus Calculations**: Averages odds across multiple sportsbooks
* **JSON Output**: Clean, structured format for easy consumption
* **Cloud Upload**: Automatic sync to DigitalOcean Spaces (S3-compatible)
* **Automation Ready**: Built for scheduled execution via cron
* **Error Handling**: Robust error handling and logging
* **Configurable**: Easy configuration via JSON file

## 📋 Requirements

* Python 3.7+
* Sports betting odds API key (The Odds API recommended)
* DigitalOcean Spaces account (optional, for cloud hosting)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd "/Users/danielstrauss/Desktop/CursorProjects/NBA Odds"
python3 setup.py
```

The setup script will:

* Install required dependencies
* Securely collect your API key
* Configure DigitalOcean Spaces (optional)
* Create example cron jobs

### 2. Test the Installation

```bash
python3 nba_odds_fetcher.py
```

This will:

* Fetch current NBA odds
* Generate `nba_odds.json` and `nba_odds.min.json`
* Upload to DigitalOcean Spaces (if configured)

### 3. Set up Automation

Use the interactive installer:

```bash
chmod +x install_cron.sh
./install_cron.sh
```

Or manually edit your crontab:

```bash
# Edit your crontab
crontab -e

# Add a line like this (update the path):
*/5 * * * * cd /path/to/NBA\ Odds && /usr/bin/python3 nba_odds_fetcher.py >> cron.log 2>&1
```

## 📁 Output Format

The script generates JSON in this structure:

```json
[
  {
    "game_id": "string",
    "home_team": "string", 
    "away_team": "string",
    "game_time": "ISO 8601 format",
    "odds": {
      "consensus": {
        "spread": {
          "home": -3.5,
          "away": 3.5
        },
        "moneyline": {
          "home": -160,
          "away": 140
        },
        "total": {
          "over": 220.5,
          "under": 220.5
        }
      },
      "sportsbooks": {
        "DraftKings": {
          "spread": { "home": -3.5, "away": 3.5 },
          "moneyline": { "home": -160, "away": 140 },
          "total": { "over": 220.5, "under": 220.5 }
        }
      }
    },
    "last_updated": "ISO 8601 format"
  }
]
```

## ⚙️ Configuration

### Environment Variables (.env)

```bash
# Required
ODDS_API_KEY=your_api_key_here

# Optional (for DigitalOcean Spaces)
SPACES_ACCESS_KEY=your_spaces_access_key
SPACES_SECRET_KEY=your_spaces_secret_key
```

### Configuration File (config.json)

Key settings:

```json
{
  "api": {
    "sport": "basketball_nba",
    "regions": "us",
    "markets": "h2h,spreads,totals"
  },
  "spaces": {
    "enabled": true,
    "bucket_name": "your-bucket-name",
    "cache_control": "max-age=300"
  }
}
```

## 🔧 Advanced Usage

### Test Run with Detailed Output

```bash
python3 run_once.py
```

### Check System Status

```bash
python3 status.py
```

This displays:
- Configuration status
- Recent log entries
- Output file information
- API quota remaining
- Cron job status

### Test DigitalOcean Spaces Connection

```bash
python3 test_spaces.py
```

### Different Sports

Modify `config.json`:

```json
{
  "api": {
    "sport": "basketball_ncaab"  // College Basketball
  }
}
```

Available sports from The Odds API:
- `basketball_nba` - NBA
- `basketball_ncaab` - NCAA Basketball
- `basketball_wnba` - WNBA
- See [The Odds API docs](https://the-odds-api.com/liveapi/guides/v4/) for full list

## 📊 Consensus Calculations

The script calculates consensus odds by:

1. **Spreads & Totals**: Simple arithmetic mean across all sportsbooks
2. **Moneylines**: Converts to implied probabilities, averages them, then converts back to American odds

This provides more accurate consensus than simple arithmetic means for moneylines.

## 🌐 DigitalOcean Spaces Setup

1. Create a DigitalOcean Spaces bucket
2. Generate API keys in your DO account
3. Update `.env` with your credentials
4. Set `"enabled": true` in config.json
5. Your JSON files will be publicly accessible at:

```
https://bucket-name.region.digitaloceanspaces.com/nba_odds.json
https://bucket-name.region.digitaloceanspaces.com/nba_odds.min.json
```

## 📅 Scheduling Options

### Cron (Linux/macOS)

Use the interactive installer:

```bash
./install_cron.sh
```

Or manually add to crontab:

```bash
# Every 5 minutes during NBA season
*/5 * * * * cd /path/to/project && python3 nba_odds_fetcher.py >> cron.log 2>&1

# Every 15 minutes
*/15 * * * * cd /path/to/project && python3 nba_odds_fetcher.py >> cron.log 2>&1

# During game days only (example: 4 PM to midnight ET)
*/5 16-23 * * * cd /path/to/project && python3 nba_odds_fetcher.py >> cron.log 2>&1
```

### systemd Timer (Linux)

Create `/etc/systemd/system/nba-odds.service`:

```ini
[Unit]
Description=NBA Odds Fetcher

[Service]
Type=oneshot
User=your-user
WorkingDirectory=/path/to/project
ExecStart=/usr/bin/python3 nba_odds_fetcher.py
EnvironmentFile=/path/to/project/.env
```

Create `/etc/systemd/system/nba-odds.timer`:

```ini
[Unit]
Description=Run NBA Odds Fetcher every 5 minutes

[Timer]
OnCalendar=*:0/5
Persistent=true

[Install]
WantedBy=timers.target
```

Enable with:

```bash
sudo systemctl enable nba-odds.timer
sudo systemctl start nba-odds.timer
```

### GitHub Actions

Create `.github/workflows/fetch-odds.yml`:

```yaml
name: Fetch NBA Odds
on:
  schedule:
    - cron: '*/5 * * * *'  # Every 5 minutes
  workflow_dispatch:

jobs:
  fetch:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - run: pip install -r requirements.txt
      - run: python3 nba_odds_fetcher.py
        env:
          ODDS_API_KEY: ${{ secrets.ODDS_API_KEY }}
          SPACES_ACCESS_KEY: ${{ secrets.SPACES_ACCESS_KEY }}
          SPACES_SECRET_KEY: ${{ secrets.SPACES_SECRET_KEY }}
```

## 🚀 Deployment to DigitalOcean

### Automated Deployment

```bash
chmod +x deploy_droplet.sh
./deploy_droplet.sh
```

Follow the prompts to deploy to your DigitalOcean Droplet.

### Quick Updates

After initial deployment, push code changes quickly:

```bash
./quick_deploy.sh
```

### Manual Deployment

See [deploy_to_digitalocean.md](deploy_to_digitalocean.md) for detailed manual deployment instructions.

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**: Check `.env` file and API key validity
2. **Import Errors**: Run `pip install -r requirements.txt`
3. **Permission Denied**: Check file permissions and paths in cron jobs
4. **Spaces Upload Fails**: Verify credentials and bucket name

### Logs

Check `nba_odds_fetcher.log` for detailed execution logs:

```bash
tail -f nba_odds_fetcher.log
```

### Testing

```bash
# Test API connection
python3 -c "from nba_odds_fetcher import NBAOddsFetcher; f = NBAOddsFetcher(); print('✅ Setup OK' if f.api_key else '❌ No API key')"

# Test with verbose output
python3 run_once.py

# Check system status
python3 status.py

# Test Spaces upload
python3 test_spaces.py
```

## 📈 Monitoring

* Monitor `nba_odds_fetcher.log` for errors
* Check file timestamps: `ls -la nba_odds*.json`
* Verify Spaces uploads in your DO console
* Use `cron.log` for cron job monitoring
* Run `python3 status.py` for comprehensive status check

## 📦 Project Structure

```
NBA Odds/
├── nba_odds_fetcher.py      # Main fetcher script
├── config.json               # Configuration file
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (not in git)
├── .gitignore               # Git ignore rules
├── README.md                # This file
│
├── setup.py                 # Initial setup wizard
├── run_once.py              # Test run script
├── status.py                # Status checker
├── test_spaces.py           # Spaces connection test
│
├── install_cron.sh          # Cron installer
├── run_fetcher.sh           # Simple wrapper script
├── deploy_droplet.sh        # Droplet deployment
├── quick_deploy.sh          # Quick update script
└── deploy_to_digitalocean.md # Deployment guide
```

## 🔒 Security Notes

* API keys are stored in `.env` (git-ignored)
* Never commit credentials to version control
* Use environment variables in production
* Restrict Spaces bucket permissions as needed
* Consider using private buckets with signed URLs for sensitive data

## 💰 Cost Estimates

### API Usage

If running every 5 minutes:
- Per hour: 12 calls
- Per day: 288 calls
- Per month: ~8,640 calls

Check [The Odds API pricing](https://the-odds-api.com/#get-access) for your plan limits.

### Infrastructure

- **DigitalOcean Droplet**: $4-6/month (Basic plan sufficient)
- **DigitalOcean Spaces**: $5/month (250GB storage + 1TB transfer)
- **Total**: ~$10-15/month

## 🎯 Use Cases

### Live Odds Feed for Website

```html
<script>
fetch('https://your-bucket.region.digitaloceanspaces.com/nba_odds.min.json')
  .then(response => response.json())
  .then(data => {
    // Display odds on your website
    console.log(`Found ${data.length} games`);
  });
</script>
```

### Mobile App Integration

```swift
// iOS Swift example
let url = URL(string: "https://your-bucket.region.digitaloceanspaces.com/nba_odds.json")!
URLSession.shared.dataTask(with: url) { data, response, error in
    if let data = data {
        let odds = try? JSONDecoder().decode([NBAGame].self, from: data)
        // Use odds data
    }
}.resume()
```

### Discord Bot

```python
import requests
import discord

odds_url = "https://your-bucket.region.digitaloceanspaces.com/nba_odds.json"
response = requests.get(odds_url)
games = response.json()

# Post odds to Discord channel
```

## 🔄 Updates and Maintenance

### Updating the Script

1. Pull latest changes from GitHub
2. Test locally: `python3 run_once.py`
3. Deploy to server: `./quick_deploy.sh`
4. Monitor logs: `tail -f nba_odds_fetcher.log`

### Backing Up Configuration

```bash
# Backup your configuration
tar -czf nba-odds-backup.tar.gz .env config.json

# Restore if needed
tar -xzf nba-odds-backup.tar.gz
```

## 📚 Additional Resources

- [The Odds API Documentation](https://the-odds-api.com/liveapi/guides/v4/)
- [DigitalOcean Spaces Documentation](https://docs.digitalocean.com/products/spaces/)
- [Python Cron Guide](https://schedule.readthedocs.io/)
- [Deployment Guide](deploy_to_digitalocean.md)

## 🤝 Support

For issues:

1. Check the troubleshooting section above
2. Review logs in `nba_odds_fetcher.log`
3. Verify your API key and configuration
4. Run `python3 status.py` for diagnostic information
5. Test with `python3 run_once.py` for detailed output

## 📝 License

This project is provided as-is for personal/educational use. Ensure compliance with your odds data provider's terms of service.

## 🏀 About

Built to provide reliable, up-to-date NBA betting odds data for websites, apps, and analysis tools. Designed for efficiency and ease of deployment.

---

**Happy Betting! 🏀📊**

