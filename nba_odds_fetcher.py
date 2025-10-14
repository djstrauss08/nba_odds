#!/usr/bin/env python3
"""
NBA Odds Fetcher
Fetches NBA betting odds from The Odds API, calculates consensus averages,
and uploads to DigitalOcean Spaces.
"""

import os
import json
import logging
import requests
from datetime import datetime
from typing import Dict, List, Optional
from dotenv import load_dotenv
import boto3
from statistics import mean

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('nba_odds_fetcher.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class NBAOddsFetcher:
    """Fetches and processes NBA betting odds"""
    
    def __init__(self, config_path: str = 'config.json'):
        """Initialize the NBA odds fetcher"""
        self.api_key = os.getenv('ODDS_API_KEY')
        if not self.api_key:
            raise ValueError("ODDS_API_KEY not found in environment variables")
        
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.api_config = self.config['api']
        self.spaces_config = self.config.get('spaces', {})
        
        # Initialize DigitalOcean Spaces client if enabled
        self.spaces_client = None
        if self.spaces_config.get('enabled', False):
            self._init_spaces_client()
    
    def _init_spaces_client(self):
        """Initialize DigitalOcean Spaces (S3-compatible) client"""
        try:
            access_key = os.getenv('SPACES_ACCESS_KEY')
            secret_key = os.getenv('SPACES_SECRET_KEY')
            
            if not access_key or not secret_key:
                logger.warning("Spaces credentials not found. Upload will be disabled.")
                self.spaces_config['enabled'] = False
                return
            
            self.spaces_client = boto3.client(
                's3',
                endpoint_url=f"https://{self.spaces_config['region']}.digitaloceanspaces.com",
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key
            )
            logger.info("DigitalOcean Spaces client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Spaces client: {e}")
            self.spaces_config['enabled'] = False
    
    def fetch_odds(self) -> Optional[List[Dict]]:
        """Fetch NBA odds from The Odds API"""
        url = f"{self.api_config['base_url']}/{self.api_config['sport']}/odds"
        
        params = {
            'apiKey': self.api_key,
            'regions': self.api_config['regions'],
            'markets': self.api_config['markets'],
            'oddsFormat': self.api_config.get('odds_format', 'american')
        }
        
        try:
            logger.info("Fetching NBA odds from API...")
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully fetched odds for {len(data)} games")
            
            # Log API usage
            remaining = response.headers.get('x-requests-remaining')
            used = response.headers.get('x-requests-used')
            if remaining:
                logger.info(f"API requests remaining: {remaining} (used: {used})")
            
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching odds: {e}")
            return None
    
    def calculate_consensus(self, bookmaker_odds: List[Dict]) -> Dict:
        """Calculate consensus odds across all sportsbooks"""
        consensus = {}
        
        # Collect all odds by market type
        spreads_home = []
        spreads_away = []
        moneylines_home = []
        moneylines_away = []
        totals_over = []
        totals_under = []
        
        for bookmaker in bookmaker_odds:
            for market in bookmaker.get('markets', []):
                market_key = market['key']
                outcomes = market['outcomes']
                
                if market_key == 'spreads':
                    for outcome in outcomes:
                        if outcome['name'] == bookmaker_odds[0].get('home_team'):
                            spreads_home.append(outcome['point'])
                        else:
                            spreads_away.append(outcome['point'])
                
                elif market_key == 'h2h':  # Moneyline
                    for outcome in outcomes:
                        if outcome['name'] == bookmaker_odds[0].get('home_team'):
                            moneylines_home.append(outcome['price'])
                        else:
                            moneylines_away.append(outcome['price'])
                
                elif market_key == 'totals':
                    for outcome in outcomes:
                        if outcome['name'] == 'Over':
                            totals_over.append(outcome['point'])
                        elif outcome['name'] == 'Under':
                            totals_under.append(outcome['point'])
        
        # Calculate averages
        if spreads_home and spreads_away:
            consensus['spread'] = {
                'home': round(mean(spreads_home), 1),
                'away': round(mean(spreads_away), 1)
            }
        
        if moneylines_home and moneylines_away:
            # Convert to implied probabilities, average, then convert back
            consensus['moneyline'] = {
                'home': self._average_american_odds(moneylines_home),
                'away': self._average_american_odds(moneylines_away)
            }
        
        if totals_over and totals_under:
            consensus['total'] = {
                'over': round(mean(totals_over), 1),
                'under': round(mean(totals_under), 1)
            }
        
        return consensus
    
    def _average_american_odds(self, odds_list: List[float]) -> int:
        """Average American odds by converting to implied probability"""
        probabilities = []
        for odds in odds_list:
            if odds > 0:
                prob = 100 / (odds + 100)
            else:
                prob = abs(odds) / (abs(odds) + 100)
            probabilities.append(prob)
        
        avg_prob = mean(probabilities)
        
        # Convert back to American odds
        if avg_prob >= 0.5:
            american_odds = -(avg_prob * 100) / (1 - avg_prob)
        else:
            american_odds = ((1 - avg_prob) * 100) / avg_prob
        
        return int(round(american_odds))
    
    def process_game_data(self, game_data: Dict) -> Dict:
        """Process raw game data into structured format"""
        processed = {
            'game_id': game_data['id'],
            'home_team': game_data['home_team'],
            'away_team': game_data['away_team'],
            'game_time': game_data['commence_time'],
            'odds': {
                'consensus': self.calculate_consensus(game_data['bookmakers']),
                'sportsbooks': {}
            },
            'last_updated': datetime.utcnow().isoformat() + 'Z'
        }
        
        # Add individual sportsbook odds
        for bookmaker in game_data.get('bookmakers', []):
            book_name = bookmaker['title']
            book_odds = {}
            
            for market in bookmaker.get('markets', []):
                market_key = market['key']
                outcomes = market['outcomes']
                
                if market_key == 'spreads':
                    book_odds['spread'] = {}
                    for outcome in outcomes:
                        team_type = 'home' if outcome['name'] == game_data['home_team'] else 'away'
                        book_odds['spread'][team_type] = outcome['point']
                
                elif market_key == 'h2h':
                    book_odds['moneyline'] = {}
                    for outcome in outcomes:
                        team_type = 'home' if outcome['name'] == game_data['home_team'] else 'away'
                        book_odds['moneyline'][team_type] = outcome['price']
                
                elif market_key == 'totals':
                    book_odds['total'] = {}
                    for outcome in outcomes:
                        if outcome['name'] == 'Over':
                            book_odds['total']['over'] = outcome['point']
                        elif outcome['name'] == 'Under':
                            book_odds['total']['under'] = outcome['point']
            
            processed['odds']['sportsbooks'][book_name] = book_odds
        
        return processed
    
    def save_json(self, data: List[Dict], filename: str = 'nba_odds.json'):
        """Save processed odds data to JSON file"""
        try:
            # Save formatted JSON
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Saved odds data to {filename}")
            
            # Save minified JSON
            minified_name = filename.replace('.json', '.min.json')
            with open(minified_name, 'w') as f:
                json.dump(data, f, separators=(',', ':'))
            logger.info(f"Saved minified odds data to {minified_name}")
            
            return True
        except Exception as e:
            logger.error(f"Error saving JSON: {e}")
            return False
    
    def upload_to_spaces(self, filename: str):
        """Upload JSON file to DigitalOcean Spaces"""
        if not self.spaces_config.get('enabled', False) or not self.spaces_client:
            logger.info("Spaces upload disabled or not configured")
            return False
        
        try:
            bucket_name = self.spaces_config['bucket_name']
            
            # Upload both regular and minified versions
            for file in [filename, filename.replace('.json', '.min.json')]:
                if not os.path.exists(file):
                    continue
                
                with open(file, 'rb') as f:
                    self.spaces_client.put_object(
                        Bucket=bucket_name,
                        Key=os.path.basename(file),
                        Body=f,
                        ACL='public-read',
                        ContentType='application/json',
                        CacheControl=self.spaces_config.get('cache_control', 'max-age=300')
                    )
                
                url = f"https://{bucket_name}.{self.spaces_config['region']}.digitaloceanspaces.com/{os.path.basename(file)}"
                logger.info(f"Uploaded {file} to: {url}")
            
            return True
        except Exception as e:
            logger.error(f"Error uploading to Spaces: {e}")
            return False
    
    def run(self):
        """Main execution method"""
        logger.info("=" * 60)
        logger.info("NBA Odds Fetcher - Starting")
        logger.info("=" * 60)
        
        # Fetch odds
        raw_odds = self.fetch_odds()
        if not raw_odds:
            logger.error("Failed to fetch odds. Exiting.")
            return False
        
        # Process data
        logger.info("Processing odds data...")
        processed_data = []
        for game in raw_odds:
            try:
                processed_game = self.process_game_data(game)
                processed_data.append(processed_game)
            except Exception as e:
                logger.error(f"Error processing game {game.get('id', 'unknown')}: {e}")
        
        logger.info(f"Successfully processed {len(processed_data)} games")
        
        # Save to file
        if not self.save_json(processed_data):
            logger.error("Failed to save JSON files")
            return False
        
        # Upload to Spaces
        self.upload_to_spaces('nba_odds.json')
        
        logger.info("=" * 60)
        logger.info("NBA Odds Fetcher - Completed Successfully")
        logger.info("=" * 60)
        return True


def main():
    """Main entry point"""
    try:
        fetcher = NBAOddsFetcher()
        success = fetcher.run()
        exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        exit(1)


if __name__ == '__main__':
    main()

