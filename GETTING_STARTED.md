# Getting Started with NBA Odds Fetcher

## ✅ Project Created Successfully!

Your NBA Odds Fetcher is ready to use. Here's everything you need to know to get started.

## 📁 What Was Created

All the files from your NFL odds project have been adapted for NBA:

- ✅ `nba_odds_fetcher.py` - Main fetcher (changed from `nfl_odds_fetcher.py`)
- ✅ `config.json` - Updated to use `basketball_nba` instead of NFL
- ✅ All supporting scripts (setup, status, testing, deployment)
- ✅ Git repository initialized and initial commit made
- ✅ All scripts made executable

## 🚀 Next Steps

### Step 1: Push to GitHub

Create a new repository on GitHub (don't initialize it with README):

```bash
# In your terminal, run these commands:
cd "/Users/danielstrauss/Desktop/CursorProjects/NBA Odds"

# Add your GitHub repository as remote (replace with your actual repo URL)
git remote add origin https://github.com/djstrauss08/nba_odds.git

# Push your code
git branch -M main
git push -u origin main
```

**To create the GitHub repo:**
1. Go to https://github.com/new
2. Repository name: `nba_odds`
3. Description: "NBA betting odds fetcher with DigitalOcean Spaces integration"
4. Keep it public (or private if you prefer)
5. **Do NOT** check "Add a README file" (we already have one)
6. Click "Create repository"
7. Copy the remote URL and use it in the commands above

### Step 2: Configure Your Environment

Run the setup wizard:

```bash
cd "/Users/danielstrauss/Desktop/CursorProjects/NBA Odds"
python3 setup.py
```

You'll need:
- **Your Odds API Key** (same one you used for NFL - from https://the-odds-api.com)
- **DigitalOcean Spaces credentials** (Access Key and Secret Key)
- **Spaces bucket name** (create a new bucket or use existing one)

### Step 3: Test Locally

```bash
# Test the fetcher
python3 run_once.py

# Check status
python3 status.py

# Test DigitalOcean Spaces connection
python3 test_spaces.py
```

### Step 4: Deploy to DigitalOcean

**Option A: Automated Deployment**
```bash
./deploy_droplet.sh
```

**Option B: Manual Deployment**
See `deploy_to_digitalocean.md` for detailed instructions.

### Step 5: Set Up Automation

**On your local machine or server:**
```bash
./install_cron.sh
```

This will guide you through setting up automated updates (every 5 minutes, 15 minutes, etc.).

## 📊 Your Odds Feed URL

Once deployed and running, your NBA odds will be available at:

```
https://YOUR-BUCKET-NAME.REGION.digitaloceanspaces.com/nba_odds.json
https://YOUR-BUCKET-NAME.REGION.digitaloceanspaces.com/nba_odds.min.json
```

Example:
```
https://sports-betting-data.nyc3.digitaloceanspaces.com/nba_odds.json
```

## 🔑 Key Differences from NFL Version

| Aspect | NFL Version | NBA Version |
|--------|-------------|-------------|
| Sport | `americanfootball_nfl` | `basketball_nba` |
| File prefix | `nfl_odds` | `nba_odds` |
| Typical total | 45-50 points | 210-230 points |
| Season | Sept-Feb | Oct-June |
| Games per week | ~16 games | ~80+ games |

## ⚙️ API Key Usage

**Important:** You can use the **same API key** for both NFL and NBA odds. The Odds API supports multiple sports with one key.

### Expected API Usage

If running every 5 minutes:
- **Per hour:** 12 API calls
- **Per day:** 288 API calls  
- **Per month:** ~8,640 API calls

Make sure your Odds API plan supports this volume. If needed, adjust the cron schedule to run less frequently.

## 💡 Quick Commands Reference

```bash
# Setup and configuration
python3 setup.py                    # Initial setup wizard
python3 status.py                   # Check system status
python3 test_spaces.py             # Test DigitalOcean connection

# Testing
python3 run_once.py                # Run fetcher once with output
python3 nba_odds_fetcher.py        # Run fetcher (standard)

# Deployment
./deploy_droplet.sh                # Deploy to DigitalOcean droplet
./quick_deploy.sh                  # Quick update after changes
./install_cron.sh                  # Set up automated updates

# Monitoring
tail -f nba_odds_fetcher.log       # Watch logs in real-time
tail -f cron.log                   # Watch cron job logs
cat nba_odds.json                  # View latest odds data
```

## 🌐 Using Your Odds Feed

### In a Website

```javascript
fetch('https://your-bucket.region.digitaloceanspaces.com/nba_odds.min.json')
  .then(response => response.json())
  .then(games => {
    games.forEach(game => {
      console.log(`${game.away_team} @ ${game.home_team}`);
      console.log(`Spread: ${game.odds.consensus.spread.home}`);
    });
  });
```

### In Python

```python
import requests

url = "https://your-bucket.region.digitaloceanspaces.com/nba_odds.json"
response = requests.get(url)
games = response.json()

for game in games:
    print(f"{game['away_team']} @ {game['home_team']}")
    if 'consensus' in game['odds']:
        print(f"Spread: {game['odds']['consensus']['spread']['home']}")
```

## 🔧 Configuration Tips

### Update Frequency

For NBA, you might want different schedules based on game times:

```bash
# During game hours (evening games) - every 5 minutes
*/5 17-23 * * * cd /path && python3 nba_odds_fetcher.py

# Off-hours - every 30 minutes
*/30 0-16 * * * cd /path && python3 nba_odds_fetcher.py
```

### Cache Control

In `config.json`, the `cache_control` setting determines how long browsers/CDNs cache your file:

```json
{
  "spaces": {
    "cache_control": "max-age=300"  // 5 minutes
  }
}
```

Adjust based on your update frequency.

## 🆘 Troubleshooting

### "No API key found"
- Run `python3 setup.py` to configure your `.env` file
- Verify `.env` exists and contains `ODDS_API_KEY=your_key`

### "No games found"
- NBA games may not be scheduled at that time
- Check the season schedule (October-June)
- Verify the API is working: `python3 status.py`

### "Spaces upload failed"
- Run `python3 test_spaces.py` to diagnose
- Verify bucket name and region in `config.json`
- Check Spaces credentials in `.env`

### "Permission denied" for scripts
```bash
chmod +x *.sh *.py
```

## 📚 Documentation

- **README.md** - Full documentation
- **deploy_to_digitalocean.md** - Deployment guide
- **This file** - Quick start guide

## 💰 Cost Reminder

- **Odds API:** Check your plan limits
- **DigitalOcean Droplet:** $4-6/month
- **DigitalOcean Spaces:** $5/month
- **Total:** ~$10-15/month

## ✨ You're All Set!

Your NBA odds fetcher is ready to go. Start with:

```bash
python3 setup.py
```

Then test with:

```bash
python3 run_once.py
```

Happy coding! 🏀

---

**Questions?** Review the full README.md or check the logs in `nba_odds_fetcher.log`.

