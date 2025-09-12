#!/usr/bin/env python3
"""
Simple Tournament Predictor - Easy Interface
Predict tournament matches with your own data

Usage:
    python predict_tournament.py
"""

from tournament_predictor import TournamentPredictor

def main():
    """Simple interface for tournament predictions"""
    
    print("🎾 TENNIS TOURNAMENT PREDICTOR")
    print("=" * 40)
    
    try:
        # Initialize predictor
        predictor = TournamentPredictor()
        
        # Show supported tournaments
        print("\n🏆 SUPPORTED TOURNAMENTS:")
        predictor.scraper.list_supported_tournaments()
        
        # Get tournament choice
        print("\n📋 SELECT TOURNAMENT:")
        print("Enter the exact tournament name from the list above")
        tournament_name = input("\nTournament: ").strip()
        
        if not tournament_name:
            print("❌ No tournament selected")
            return
        
        if tournament_name not in predictor.scraper.major_tournaments:
            print(f"❌ Tournament '{tournament_name}' not supported")
            print("Use the exact name from the list above")
            return
        
        # Get tournament data
        print(f"\n🔍 Setting up {tournament_name}...")
        tournament_data = predictor.scraper.scrape_flashscore_draw(tournament_name)
        
        if not tournament_data:
            print("❌ Failed to get tournament data")
            return
        
        # Make predictions
        print(f"\n🎯 Making predictions...")
        results = predictor.predict_tournament_round(tournament_data, "first_round")
        
        if results:
            print(f"\n✅ Predictions completed!")
            print(f"📊 {results['summary']['predictions_made']} predictions made")
            print(f"⚠️  {results['summary']['matches_skipped']} matches skipped")
            
            # Save results with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"outputs/predictions_{tournament_name.replace(' ', '_')}_{timestamp}.json"
            
            import json
            with open(filename, 'w') as f:
                json.dump(results, f, indent=4, default=str)
            
            print(f"💾 Results saved to: {filename}")
        
    except KeyboardInterrupt:
        print("\n❌ Prediction cancelled")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
