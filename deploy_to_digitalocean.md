# Deploying NBA Odds Fetcher to DigitalOcean

This guide walks you through deploying the NBA Odds Fetcher to a DigitalOcean Droplet for automated, cloud-based execution.

## Prerequisites

- DigitalOcean account
- DigitalOcean Droplet (Ubuntu 22.04 recommended)
- DigitalOcean Spaces bucket
- SSH access to your droplet
- The Odds API key

## Option 1: Automated Deployment (Recommended)

### Step 1: Configure Locally First

```bash
# Run setup on your local machine
python3 setup.py

# Test that everything works locally
python3 run_once.py
```

### Step 2: Run Deployment Script

```bash
# Make the script executable
chmod +x deploy_droplet.sh

# Run the deployment
./deploy_droplet.sh
```

Follow the prompts to enter:
- Droplet IP address
- SSH user (usually 'root')
- Deployment directory (default: /opt/nba-odds)

The script will:
- Copy all files to your droplet
- Install Python dependencies
- Test the installation
- Optionally set up a cron job

## Option 2: Manual Deployment

### Step 1: Create Droplet

1. Log into DigitalOcean
2. Create a new Droplet:
   - **Distribution**: Ubuntu 22.04 LTS
   - **Plan**: Basic ($4-6/month is sufficient)
   - **Datacenter**: Choose closest to your users
   - **Authentication**: Add your SSH key
3. Note your droplet's IP address

### Step 2: Connect to Droplet

```bash
ssh root@YOUR_DROPLET_IP
```

### Step 3: Install Dependencies

```bash
# Update system
apt-get update
apt-get upgrade -y

# Install Python and pip
apt-get install -y python3 python3-pip git

# Install required Python packages
pip3 install requests python-dotenv boto3
```

### Step 4: Create Project Directory

```bash
# Create directory
mkdir -p /opt/nba-odds
cd /opt/nba-odds
```

### Step 5: Upload Files

From your **local machine**, upload the project files:

```bash
# Replace YOUR_DROPLET_IP with your actual IP
scp nba_odds_fetcher.py root@YOUR_DROPLET_IP:/opt/nba-odds/
scp config.json root@YOUR_DROPLET_IP:/opt/nba-odds/
scp requirements.txt root@YOUR_DROPLET_IP:/opt/nba-odds/
scp .env root@YOUR_DROPLET_IP:/opt/nba-odds/
scp *.py root@YOUR_DROPLET_IP:/opt/nba-odds/
scp *.sh root@YOUR_DROPLET_IP:/opt/nba-odds/
```

Or use SFTP, rsync, or git clone if your code is in a repository.

### Step 6: Configure Environment

Back on your **droplet**, edit the .env file:

```bash
cd /opt/nba-odds
nano .env
```

Add your credentials:
```
ODDS_API_KEY=your_api_key_here
SPACES_ACCESS_KEY=your_spaces_key
SPACES_SECRET_KEY=your_spaces_secret
```

Update config.json:
```bash
nano config.json
```

Set your bucket name and region:
```json
{
  "spaces": {
    "enabled": true,
    "bucket_name": "your-bucket-name",
    "region": "nyc3"
  }
}
```

### Step 7: Test Installation

```bash
# Test Spaces connection
python3 test_spaces.py

# Run fetcher once
python3 run_once.py

# Check status
python3 status.py
```

### Step 8: Set Up Cron Job

```bash
# Make install script executable
chmod +x install_cron.sh

# Run the cron installer
./install_cron.sh
```

Or manually edit crontab:

```bash
crontab -e
```

Add this line (adjust path if needed):
```
*/5 * * * * cd /opt/nba-odds && /usr/bin/python3 nba_odds_fetcher.py >> /opt/nba-odds/cron.log 2>&1
```

This runs the fetcher every 5 minutes.

### Step 9: Monitor

```bash
# View recent logs
tail -f /opt/nba-odds/nba_odds_fetcher.log

# View cron logs
tail -f /opt/nba-odds/cron.log

# Check status
python3 /opt/nba-odds/status.py
```

## Updating Your Deployment

### Quick Update (Automated)

```bash
# From your local machine
./quick_deploy.sh
```

### Manual Update

```bash
# From your local machine, upload changed files
scp nba_odds_fetcher.py root@YOUR_DROPLET_IP:/opt/nba-odds/

# Files will be picked up on next cron run (no restart needed)
```

## Accessing Your Odds Feed

Once deployed, your odds data will be publicly accessible at:

```
https://your-bucket-name.region.digitaloceanspaces.com/nba_odds.json
https://your-bucket-name.region.digitaloceanspaces.com/nba_odds.min.json
```

Example:
```
https://nba-betting-data.nyc3.digitaloceanspaces.com/nba_odds.json
```

You can use this URL in your website, app, or any other service.

## Securing Your Bucket

By default, files are uploaded with public-read access. To restrict access:

1. In DigitalOcean Spaces console, go to your bucket
2. Click "Settings" → "CORS Configurations"
3. Add allowed origins (your website domain)
4. Or use signed URLs for private access

## Cost Estimates

- **Droplet**: $4-6/month (Basic plan is sufficient)
- **Spaces**: $5/month (includes 250GB storage + 1TB transfer)
- **Odds API**: Depends on your plan and usage

Total: ~$10-15/month

## Troubleshooting

### Cron job not running

```bash
# Check if cron service is running
systemctl status cron

# View crontab
crontab -l

# Check cron logs
tail -f /var/log/syslog | grep CRON
```

### Upload failing

```bash
# Test Spaces connection
python3 test_spaces.py

# Check credentials
cat .env | grep SPACES

# Verify bucket name and region in config.json
```

### API errors

```bash
# Check API key
cat .env | grep ODDS_API_KEY

# Test API manually
python3 -c "from nba_odds_fetcher import NBAOddsFetcher; f = NBAOddsFetcher(); print(f.fetch_odds())"
```

### High API usage

The script makes one API call per execution. If running every 5 minutes:
- Per hour: 12 calls
- Per day: 288 calls
- Per month: ~8,640 calls

Adjust cron frequency if you're hitting API limits.

## Best Practices

1. **Monitor logs regularly**: Set up log rotation to prevent disk filling
   ```bash
   # Add to /etc/logrotate.d/nba-odds
   /opt/nba-odds/*.log {
       daily
       rotate 7
       compress
       missingok
       notifempty
   }
   ```

2. **Set up alerts**: Use DigitalOcean monitoring or external service

3. **Backup configuration**: Keep a backup of your .env and config.json

4. **Test after changes**: Always run `python3 status.py` after making changes

5. **Use version control**: Keep your code in git for easy rollbacks

## Advanced: Using systemd Instead of Cron

For more control, use systemd timers:

```bash
# Create service file
nano /etc/systemd/system/nba-odds.service
```

```ini
[Unit]
Description=NBA Odds Fetcher

[Service]
Type=oneshot
User=root
WorkingDirectory=/opt/nba-odds
ExecStart=/usr/bin/python3 nba_odds_fetcher.py
EnvironmentFile=/opt/nba-odds/.env
```

```bash
# Create timer file
nano /etc/systemd/system/nba-odds.timer
```

```ini
[Unit]
Description=Run NBA Odds Fetcher every 5 minutes

[Timer]
OnCalendar=*:0/5
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
# Enable and start
systemctl daemon-reload
systemctl enable nba-odds.timer
systemctl start nba-odds.timer

# Check status
systemctl status nba-odds.timer
systemctl list-timers
```

## Support

For issues:
1. Check logs: `/opt/nba-odds/nba_odds_fetcher.log`
2. Run status check: `python3 status.py`
3. Test manually: `python3 run_once.py`
4. Review this deployment guide

