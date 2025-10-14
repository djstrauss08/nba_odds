#!/usr/bin/env python3
"""
Run Once - Test script for NBA Odds Fetcher
Runs the fetcher once and displays results
"""

import sys
from nba_odds_fetcher import NBAOddsFetcher
import json


def main():
    """Run the fetcher once and display results"""
    print("\n" + "🏀" * 30)
    print("  NBA ODDS FETCHER - TEST RUN")
    print("🏀" * 30 + "\n")
    
    try:
        # Initialize and run fetcher
        fetcher = NBAOddsFetcher()
        success = fetcher.run()
        
        if not success:
            print("\n❌ Fetcher failed to run successfully")
            return 1
        
        # Display results
        print("\n" + "=" * 60)
        print("  RESULTS PREVIEW")
        print("=" * 60 + "\n")
        
        try:
            with open('nba_odds.json', 'r') as f:
                data = json.load(f)
            
            print(f"Total games fetched: {len(data)}")
            print("\nGames:")
            
            for game in data[:5]:  # Show first 5 games
                print(f"\n  {game['away_team']} @ {game['home_team']}")
                print(f"  Time: {game['game_time']}")
                
                if game['odds']['consensus']:
                    cons = game['odds']['consensus']
                    
                    if 'spread' in cons:
                        print(f"  Spread: {game['home_team']} {cons['spread']['home']}")
                    
                    if 'moneyline' in cons:
                        home_ml = cons['moneyline']['home']
                        away_ml = cons['moneyline']['away']
                        print(f"  Moneyline: {game['home_team']} {home_ml:+d}, {game['away_team']} {away_ml:+d}")
                    
                    if 'total' in cons:
                        print(f"  Total: {cons['total']['over']} (O/U)")
                
                print(f"  Sportsbooks: {len(game['odds']['sportsbooks'])}")
            
            if len(data) > 5:
                print(f"\n  ... and {len(data) - 5} more games")
            
            print("\n" + "=" * 60)
            print("  ✅ Test completed successfully!")
            print("=" * 60)
            print(f"\nOutput files:")
            print(f"  - nba_odds.json (formatted)")
            print(f"  - nba_odds.min.json (minified)")
            print(f"  - nba_odds_fetcher.log (logs)")
            
        except FileNotFoundError:
            print("❌ Output file not found")
            return 1
        except json.JSONDecodeError:
            print("❌ Invalid JSON in output file")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

