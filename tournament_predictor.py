#!/usr/bin/env python3
"""
Tournament Predictor - Real Tournament Data Scraper & Predictor
Automatically scrapes Masters 1000 and Grand Slam draws and predicts results

Usage:
    python tournament_predictor.py --tournament "Australian Open 2025"
    python tournament_predictor.py --list-tournaments
    python tournament_predictor.py --auto-next
"""

import requests
import json
import re
import argparse
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import pandas as pd
import time
import warnings
warnings.filterwarnings('ignore')

class TournamentScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Tournament mappings for major tournaments
        self.major_tournaments = {
            'Australian Open': {
                'level': 'G',
                'surface': 'Hard',
                'best_of': 5,
                'url_pattern': 'australian-open',
                'months': [1, 2]
            },
            'French Open': {
                'level': 'G', 
                'surface': 'Clay',
                'best_of': 5,
                'url_pattern': 'french-open',
                'months': [5, 6]
            },
            'Wimbledon': {
                'level': 'G',
                'surface': 'Grass', 
                'best_of': 5,
                'url_pattern': 'wimbledon',
                'months': [6, 7]
            },
            'US Open': {
                'level': 'G',
                'surface': 'Hard',
                'best_of': 5,
                'url_pattern': 'us-open',
                'months': [8, 9]
            },
            'Indian Wells': {
                'level': 'M',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'indian-wells',
                'months': [3]
            },
            'Miami Open': {
                'level': 'M',
                'surface': 'Hard', 
                'best_of': 3,
                'url_pattern': 'miami',
                'months': [3, 4]
            },
            'Monte Carlo Masters': {
                'level': 'M',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'monte-carlo',
                'months': [4]
            },
            'Madrid Open': {
                'level': 'M',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'madrid',
                'months': [4, 5]
            },
            'Rome Masters': {
                'level': 'M',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'rome',
                'months': [5]
            },
            'Canada Masters': {
                'level': 'M',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'canada',
                'months': [8]
            },
            'Cincinnati Masters': {
                'level': 'M',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'cincinnati',
                'months': [8]
            },
            'Shanghai Masters': {
                'level': 'M',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'shanghai',
                'months': [10]
            },
            'Paris Masters': {
                'level': 'M',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'paris',
                'months': [10, 11]
            },
            
            # ATP 500 Events
            'Rotterdam Open': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'rotterdam',
                'months': [2]
            },
            'Rio Open': {
                'level': 'ATP500',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'rio',
                'months': [2]
            },
            'Dubai Tennis Championships': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'dubai',
                'months': [2, 3]
            },
            'Mexican Open': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'acapulco',
                'months': [2, 3]
            },
            'Barcelona Open': {
                'level': 'ATP500',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'barcelona',
                'months': [4]
            },
            'Queens Club Championships': {
                'level': 'ATP500',
                'surface': 'Grass',
                'best_of': 3,
                'url_pattern': 'queens',
                'months': [6]
            },
            'Halle Open': {
                'level': 'ATP500',
                'surface': 'Grass',
                'best_of': 3,
                'url_pattern': 'halle',
                'months': [6]
            },
            'Hamburg Open': {
                'level': 'ATP500',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'hamburg',
                'months': [7]
            },
            'Washington Open': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'washington',
                'months': [8]
            },
            'Japan Open': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'tokyo',
                'months': [10]
            },
            'China Open': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'beijing',
                'months': [10]
            },
            'Vienna Open': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'vienna',
                'months': [10]
            },
            'Basel Open': {
                'level': 'ATP500',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'basel',
                'months': [10]
            },
            
            # Popular ATP 250 Events
            'Adelaide International': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'adelaide',
                'months': [1]
            },
            'Auckland Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'auckland',
                'months': [1]
            },
            'Montpellier Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'montpellier',
                'months': [2]
            },
            'Marseille Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'marseille',
                'months': [2]
            },
            'Delray Beach Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'delray-beach',
                'months': [2]
            },
            'Buenos Aires Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'buenos-aires',
                'months': [2]
            },
            'Santiago Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'santiago',
                'months': [2]
            },
            'Houston Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'houston',
                'months': [4]
            },
            'Marrakech Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'marrakech',
                'months': [4]
            },
            'Munich Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'munich',
                'months': [4, 5]
            },
            'Estoril Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'estoril',
                'months': [4, 5]
            },
            'Geneva Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'geneva',
                'months': [5]
            },
            'Lyon Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'lyon',
                'months': [5]
            },
            'Stuttgart Open': {
                'level': 'ATP250',
                'surface': 'Grass',
                'best_of': 3,
                'url_pattern': 'stuttgart',
                'months': [6]
            },
            'Mallorca Championships': {
                'level': 'ATP250',
                'surface': 'Grass',
                'best_of': 3,
                'url_pattern': 'mallorca',
                'months': [6]
            },
            'Eastbourne International': {
                'level': 'ATP250',
                'surface': 'Grass',
                'best_of': 3,
                'url_pattern': 'eastbourne',
                'months': [6]
            },
            'Newport Open': {
                'level': 'ATP250',
                'surface': 'Grass',
                'best_of': 3,
                'url_pattern': 'newport',
                'months': [7]
            },
            'Bastad Open': {
                'level': 'ATP250',
                'surface': 'Clay',
                'best_of': 3,
                'url_pattern': 'bastad',
                'months': [7]
            },
            'Atlanta Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'atlanta',
                'months': [7]
            },
            'Los Cabos Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'los-cabos',
                'months': [8]
            },
            'Winston-Salem Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'winston-salem',
                'months': [8]
            },
            'Metz Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'metz',
                'months': [9]
            },
            'San Diego Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'san-diego',
                'months': [10]
            },
            'Stockholm Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'stockholm',
                'months': [10]
            },
            'Antwerp Open': {
                'level': 'ATP250',
                'surface': 'Hard',
                'best_of': 3,
                'url_pattern': 'antwerp',
                'months': [10]
            }
        }
        
        # Player name normalization
        self.name_variations = {}
        self.load_player_mappings()
    
    def load_player_mappings(self):
        """Load common player name variations for matching"""
        # Common variations - can be expanded
        self.name_variations = {
            'Novak Djokovic': ['N. Djokovic', 'Djokovic N.', 'Novak DJOKOVIC'],
            'Rafael Nadal': ['R. Nadal', 'Nadal R.', 'Rafael NADAL', 'Rafa Nadal'],
            'Carlos Alcaraz': ['C. Alcaraz', 'Alcaraz C.', 'Carlos ALCARAZ'],
            'Jannik Sinner': ['J. Sinner', 'Sinner J.', 'Jannik SINNER'],
            'Daniil Medvedev': ['D. Medvedev', 'Medvedev D.', 'Daniil MEDVEDEV'],
            'Alexander Zverev': ['A. Zverev', 'Zverev A.', 'Alexander ZVEREV', 'Alex Zverev'],
            'Stefanos Tsitsipas': ['S. Tsitsipas', 'Tsitsipas S.', 'Stefanos TSITSIPAS'],
            'Taylor Fritz': ['T. Fritz', 'Fritz T.', 'Taylor FRITZ'],
            'Casper Ruud': ['C. Ruud', 'Ruud C.', 'Casper RUUD'],
            'Andrey Rublev': ['A. Rublev', 'Rublev A.', 'Andrey RUBLEV'],
            'Holger Rune': ['H. Rune', 'Rune H.', 'Holger RUNE'],
            'Felix Auger-Aliassime': ['F. Auger-Aliassime', 'Auger-Aliassime F.', 'Felix AUGER-ALIASSIME'],
            'Hubert Hurkacz': ['H. Hurkacz', 'Hurkacz H.', 'Hubert HURKACZ'],
            'Tommy Paul': ['T. Paul', 'Paul T.', 'Tommy PAUL'],
            'Lorenzo Musetti': ['L. Musetti', 'Musetti L.', 'Lorenzo MUSETTI'],
            'Ben Shelton': ['B. Shelton', 'Shelton B.', 'Ben SHELTON'],
            'Frances Tiafoe': ['F. Tiafoe', 'Tiafoe F.', 'Frances TIAFOE'],
            'Sebastian Korda': ['S. Korda', 'Korda S.', 'Sebastian KORDA'],
            'Grigor Dimitrov': ['G. Dimitrov', 'Dimitrov G.', 'Grigor DIMITROV'],
            'Karen Khachanov': ['K. Khachanov', 'Khachanov K.', 'Karen KHACHANOV']
        }
    
    def normalize_player_name(self, name):
        """Convert player name variations to standard format"""
        name = name.strip()
        
        # Check direct matches
        for standard_name, variations in self.name_variations.items():
            if name in variations or name == standard_name:
                return standard_name
        
        # Try to handle common patterns
        # Remove extra spaces and fix capitalization
        name = ' '.join(name.split())
        name = name.title()
        
        # Handle "Last, First" format
        if ',' in name:
            parts = name.split(',')
            if len(parts) == 2:
                last_name = parts[0].strip()
                first_name = parts[1].strip()
                name = f"{first_name} {last_name}"
        
        return name
    
    def create_sample_draw(self, tournament_name):
        """Create sample draw for testing purposes"""
        print(f"🎾 Creating sample first round draw for {tournament_name}...")
        
        # Sample matches for testing
        sample_matches = [
            {'player1': 'Jannik Sinner', 'player2': 'Christopher O\'Connell'},
            {'player1': 'Novak Djokovic', 'player2': 'Nishesh Basavareddy'},
            {'player1': 'Carlos Alcaraz', 'player2': 'Aleksandar Vukic'},
            {'player1': 'Taylor Fritz', 'player2': 'Jenson Brooksby'},
            {'player1': 'Daniil Medvedev', 'player2': 'Kasidit Samrej'},
            {'player1': 'Alexander Zverev', 'player2': 'Lucas Pouille'},
        ]
        
        tournament_info = self.major_tournaments[tournament_name]
        
        return {
            'tournament': tournament_name,
            'level': tournament_info['level'],
            'surface': tournament_info['surface'],
            'best_of': tournament_info['best_of'],
            'first_round_matches': sample_matches,
            'total_matches': len(sample_matches),
            'source': 'Sample Data'
        }
    
    def scrape_flashscore_draw(self, tournament_name):
        """Get tournament draw - allows user input for real matches"""
        print(f"🔍 Getting draw for {tournament_name}...")
        
        if tournament_name not in self.major_tournaments:
            print(f"❌ Tournament '{tournament_name}' not supported")
            return None
        
        print("\n📋 TOURNAMENT DRAW OPTIONS:")
        print("1. Enter matches manually (recommended)")
        print("2. Use sample data (for testing)")
        
        while True:
            try:
                choice = input("\nChoose option (1 or 2): ").strip()
                
                if choice == '1':
                    return self.get_user_tournament_matches(tournament_name)
                elif choice == '2':
                    return self.create_sample_draw(tournament_name)
                else:
                    print("Please enter 1 or 2")
                    
            except KeyboardInterrupt:
                print("\n❌ Operation cancelled")
                return None
    
    def scrape_atptour_draw(self, tournament_name):
        """Alternative: Scrape from ATP Tour official site"""
        print(f"🔍 Searching for {tournament_name} on ATP Tour...")
        
        # ATP Tour approach - more complex but official
        base_url = "https://www.atptour.com"
        
        try:
            # Search for tournament
            search_url = f"{base_url}/en/tournaments"
            response = self.session.get(search_url, timeout=10)
            
            if response.status_code == 200:
                print("✅ Connected to ATP Tour")
                # Parse tournament listings and find the specific tournament
                # This would require more detailed parsing
                
                print("⚠️  ATP Tour scraping requires tournament-specific URLs")
                print("📋 Using mock data for demonstration...")
                
                mock_draw = self.create_mock_draw(tournament_name)
                return mock_draw
            else:
                print(f"❌ Failed to connect to ATP Tour: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error accessing ATP Tour: {e}")
            return None
    
    def parse_match_list(self, match_text):
        """Parse a multi-line match list in 'Player A vs Player B' format"""
        matches = []
        lines = match_text.strip().split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue
                
            # Parse match input
            if ' vs ' in line:
                player1, player2 = line.split(' vs ', 1)
                player1 = player1.strip()
                player2 = player2.strip()
                
                if player1 and player2:
                    matches.append({
                        'player1': player1,
                        'player2': player2
                    })
                    print(f"✅ Line {line_num}: {player1} vs {player2}")
                else:
                    print(f"⚠️  Line {line_num}: Invalid format - '{line}'")
            else:
                print(f"⚠️  Line {line_num}: No 'vs' found - '{line}'")
        
        return matches
    
    def get_user_tournament_matches(self, tournament_name):
        """Let user input their own tournament matches"""
        print(f"🎾 ENTER MATCHES FOR {tournament_name}")
        print("=" * 50)
        
        tournament_info = self.major_tournaments[tournament_name]
        
        print(f"Tournament: {tournament_name}")
        print(f"Surface: {tournament_info['surface']} | Level: {tournament_info['level']} | Best of: {tournament_info['best_of']}")
        
        print("\n📋 MATCH INPUT OPTIONS:")
        print("1. Enter matches one by one")
        print("2. Paste a list of matches")
        
        while True:
            try:
                choice = input("\nChoose option (1 or 2): ").strip()
                
                if choice == '1':
                    return self._get_matches_individually(tournament_name, tournament_info)
                elif choice == '2':
                    return self._get_matches_from_list(tournament_name, tournament_info)
                else:
                    print("Please enter 1 or 2")
                    
            except KeyboardInterrupt:
                print("\n❌ Operation cancelled")
                return None
    
    def _get_matches_individually(self, tournament_name, tournament_info):
        """Get matches entered one by one"""
        print("\nEnter first round matches (press Enter with empty line to finish):")
        print("Format: Player A vs Player B")
        print("Example: Jannik Sinner vs Carlos Alcaraz")
        
        matches = []
        match_number = 1
        
        while True:
            try:
                match_input = input(f"\nMatch {match_number}: ").strip()
                
                if not match_input:
                    if matches:
                        break
                    else:
                        print("Please enter at least one match or type 'quit' to cancel")
                        continue
                
                if match_input.lower() == 'quit':
                    print("❌ Tournament entry cancelled")
                    return None
                
                # Parse match input
                if ' vs ' in match_input:
                    player1, player2 = match_input.split(' vs ', 1)
                    player1 = player1.strip()
                    player2 = player2.strip()
                    
                    if player1 and player2:
                        matches.append({
                            'player1': player1,
                            'player2': player2
                        })
                        match_number += 1
                        print(f"✅ Added: {player1} vs {player2}")
                    else:
                        print("❌ Invalid format. Use: Player A vs Player B")
                else:
                    print("❌ Invalid format. Use: Player A vs Player B (with ' vs ' between names)")
                    
            except KeyboardInterrupt:
                print("\n❌ Tournament entry cancelled")
                return None
        
        return self._finalize_matches(tournament_name, tournament_info, matches)
    
    def _get_matches_from_list(self, tournament_name, tournament_info):
        """Get matches from a pasted list"""
        print("\n📝 PASTE YOUR MATCH LIST:")
        print("Format: One match per line - 'Player A vs Player B'")
        print("Example:")
        print("Alexander Zverev vs Alejandro Tabilo")
        print("Elmer Møller vs Tommy Paul")
        print("Roberto Bautista Agut vs Johannus Fearnley")
        print("\nPaste your matches below, then press Enter twice when done:")
        
        match_lines = []
        empty_line_count = 0
        
        while True:
            try:
                line = input().strip()
                
                if not line:
                    empty_line_count += 1
                    if empty_line_count >= 2 or (empty_line_count >= 1 and match_lines):
                        break
                else:
                    empty_line_count = 0
                    match_lines.append(line)
                    
            except KeyboardInterrupt:
                print("\n❌ Tournament entry cancelled")
                return None
        
        if not match_lines:
            print("❌ No matches entered")
            return None
        
        print(f"\n🔍 Parsing {len(match_lines)} lines...")
        match_text = '\n'.join(match_lines)
        matches = self.parse_match_list(match_text)
        
        return self._finalize_matches(tournament_name, tournament_info, matches)
    
    def _finalize_matches(self, tournament_name, tournament_info, matches):
        """Finalize and return tournament data with matches"""
        if not matches:
            print("❌ No valid matches found")
            return None
        
        print(f"\n✅ Tournament setup complete!")
        print(f"📊 Total matches entered: {len(matches)}")
        
        return {
            'tournament': tournament_name,
            'level': tournament_info['level'],
            'surface': tournament_info['surface'],
            'best_of': tournament_info['best_of'],
            'first_round_matches': matches,
            'total_matches': len(matches),
            'source': 'User Input'
        }
    
    def get_next_major_tournament(self):
        """Find the next upcoming major tournament"""
        current_date = datetime.now()
        current_month = current_date.month
        
        # Simple logic to find next major tournament
        if current_month <= 1:
            return 'Australian Open'
        elif current_month <= 3:
            return 'Indian Wells'
        elif current_month <= 4:
            return 'Miami Open'
        elif current_month <= 5:
            return 'French Open'
        elif current_month <= 6:
            return 'Wimbledon'
        elif current_month <= 8:
            return 'US Open'
        elif current_month <= 10:
            return 'Shanghai Masters'
        else:
            return 'Australian Open'  # Next year
    
    def list_supported_tournaments(self):
        """List all supported tournaments organized by level"""
        print("🏆 SUPPORTED TOURNAMENTS:")
        print("=" * 50)
        
        print("\n🏆 GRAND SLAMS:")
        for name, info in self.major_tournaments.items():
            if info['level'] == 'G':
                months = ', '.join([datetime(2024, m, 1).strftime('%B') for m in info['months']])
                print(f"  • {name} ({info['surface']}, {months})")
        
        print("\n🎾 MASTERS 1000:")
        for name, info in self.major_tournaments.items():
            if info['level'] == 'M':
                months = ', '.join([datetime(2024, m, 1).strftime('%B') for m in info['months']])
                print(f"  • {name} ({info['surface']}, {months})")
        
        print("\n🥈 ATP 500:")
        for name, info in self.major_tournaments.items():
            if info['level'] == 'ATP500':
                months = ', '.join([datetime(2024, m, 1).strftime('%B') for m in info['months']])
                print(f"  • {name} ({info['surface']}, {months})")
        
        print("\n🥉 ATP 250:")
        for name, info in self.major_tournaments.items():
            if info['level'] == 'ATP250':
                months = ', '.join([datetime(2024, m, 1).strftime('%B') for m in info['months']])
                print(f"  • {name} ({info['surface']}, {months})")
        
        # Summary
        gs_count = sum(1 for info in self.major_tournaments.values() if info['level'] == 'G')
        m1000_count = sum(1 for info in self.major_tournaments.values() if info['level'] == 'M')
        atp500_count = sum(1 for info in self.major_tournaments.values() if info['level'] == 'ATP500')
        atp250_count = sum(1 for info in self.major_tournaments.values() if info['level'] == 'ATP250')
        
        print(f"\n📊 TOTAL: {len(self.major_tournaments)} tournaments")
        print(f"   • Grand Slams: {gs_count}")
        print(f"   • Masters 1000: {m1000_count}")
        print(f"   • ATP 500: {atp500_count}")
        print(f"   • ATP 250: {atp250_count}")

class TournamentPredictor:
    def __init__(self):
        self.scraper = TournamentScraper()
        # Use validated leak-free predictor
        try:
            from predict_validated import ValidatedTennisPredictor
            self.predictor = ValidatedTennisPredictor()
            print("✅ Using VALIDATED leak-free model (77.34% ROC-AUC)")
        except Exception as e:
            print(f"❌ Error loading validated predictor: {e}")
            print("💡 Make sure to run 'python train_leak_free_model.py' first to create the model")
            raise
        self.min_confidence_threshold = 0.55  # Skip matches with low confidence
    
    def predict_tournament_round(self, tournament_data, round_type="first_round"):
        """Predict a specific round of the tournament"""
        
        if round_type == "first_round":
            matches = tournament_data['first_round_matches']
            print(f"\n🎯 PREDICTING FIRST ROUND - {tournament_data['tournament']}")
        else:
            print(f"❌ Round type '{round_type}' not implemented yet")
            return None
        
        print("=" * 60)
        print(f"Tournament: {tournament_data['tournament']}")
        print(f"Surface: {tournament_data['surface']} | Level: {tournament_data['level']} | Best of: {tournament_data['best_of']}")
        print(f"Total Matches: {len(matches)}")
        print("=" * 60)
        
        predictions = []
        skipped_matches = []
        
        for i, match in enumerate(matches, 1):
            player1 = self.scraper.normalize_player_name(match['player1'])
            player2 = self.scraper.normalize_player_name(match['player2'])
            
            print(f"\nMatch {i}: {player1} vs {player2}")
            
            try:
                # Make prediction
                prediction = self.predictor.predict_match(
                    player_a=player1,
                    player_b=player2,
                    surface=tournament_data['surface'],
                    tournament_level=tournament_data['level'],
                    best_of=tournament_data['best_of']
                )
                
                # Check if we have enough data
                confidence = prediction['confidence']
                
                if confidence < self.min_confidence_threshold:
                    print(f"  ⚠️  SKIPPED - Low confidence ({confidence*100:.1f}%) - insufficient historical data")
                    skipped_matches.append({
                        'match': f"{player1} vs {player2}",
                        'reason': f"Low confidence ({confidence*100:.1f}%)",
                        'confidence': confidence
                    })
                    continue
                
                # Display prediction
                winner = prediction['predicted_winner']
                prob_1 = prediction['probability_a_wins'] * 100
                prob_2 = prediction['probability_b_wins'] * 100
                
                print(f"  🏆 Winner: {winner} ({confidence*100:.1f}% confidence)")
                print(f"  📊 Odds: {player1} {prob_1:.1f}% | {player2} {prob_2:.1f}%")
                
                if prediction['key_factors']:
                    factors = ', '.join(prediction['key_factors'])
                    print(f"  🔑 Key: {factors}")
                
                predictions.append({
                    'match_number': i,
                    'player1': player1,
                    'player2': player2,
                    'predicted_winner': winner,
                    'confidence': confidence,
                    'probability_1': prob_1,
                    'probability_2': prob_2,
                    'key_factors': prediction['key_factors']
                })
                
            except Exception as e:
                print(f"  ❌ ERROR: {e}")
                skipped_matches.append({
                    'match': f"{player1} vs {player2}",
                    'reason': f"Prediction error: {str(e)}",
                    'confidence': 0
                })
        
        # Summary
        print(f"\n📊 PREDICTION SUMMARY:")
        print("=" * 30)
        print(f"Total Matches: {len(matches)}")
        print(f"Predictions Made: {len(predictions)}")
        print(f"Matches Skipped: {len(skipped_matches)}")
        
        if skipped_matches:
            print(f"\n⚠️  SKIPPED MATCHES:")
            for skip in skipped_matches:
                print(f"  • {skip['match']} - {skip['reason']}")
        
        return {
            'tournament': tournament_data['tournament'],
            'round': round_type,
            'predictions': predictions,
            'skipped_matches': skipped_matches,
            'summary': {
                'total_matches': len(matches),
                'predictions_made': len(predictions),
                'matches_skipped': len(skipped_matches)
            }
        }
    
    def simulate_full_tournament(self, tournament_data):
        """Simulate the full tournament bracket"""
        print(f"\n🏆 FULL TOURNAMENT SIMULATION - {tournament_data['tournament']}")
        print("⚠️  Full bracket simulation not implemented yet")
        print("Currently available: First round predictions only")
        
        # Future implementation would:
        # 1. Predict first round
        # 2. Use winners to predict second round
        # 3. Continue until finals
        # 4. Show complete bracket
        
        return None

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='Tennis Tournament Predictor')
    parser.add_argument('--tournament', type=str, help='Specific tournament name')
    parser.add_argument('--list-tournaments', action='store_true', help='List supported tournaments')
    parser.add_argument('--auto-next', action='store_true', help='Predict next major tournament')
    parser.add_argument('--round', type=str, default='first_round', choices=['first_round', 'full'], help='Prediction depth')
    
    args = parser.parse_args()
    
    predictor = TournamentPredictor()
    
    if args.list_tournaments:
        predictor.scraper.list_supported_tournaments()
        return
    
    # Determine tournament
    if args.tournament:
        tournament_name = args.tournament
    elif args.auto_next:
        tournament_name = predictor.scraper.get_next_major_tournament()
        print(f"🎯 Next major tournament: {tournament_name}")
    else:
        print("🎾 TOURNAMENT PREDICTOR")
        print("=" * 30)
        predictor.scraper.list_supported_tournaments()
        
        print("\n📋 SELECT TOURNAMENT:")
        print("Enter the full tournament name from the list above")
        print("Examples: 'Australian Open', 'Indian Wells', 'French Open'")
        tournament_name = input("\nTournament: ").strip()
        
        # Validate tournament name
        if tournament_name not in predictor.scraper.major_tournaments:
            print(f"❌ Tournament '{tournament_name}' not found in supported list")
            print("Please use the exact name from the list above")
            return
    
    if not tournament_name:
        print("❌ No tournament specified")
        return
    
    # Scrape tournament data
    print(f"\n🔍 Fetching {tournament_name} data...")
    tournament_data = predictor.scraper.scrape_flashscore_draw(tournament_name)
    
    if not tournament_data:
        print("❌ Failed to get tournament data")
        return
    
    # Make predictions
    if args.round == 'first_round':
        results = predictor.predict_tournament_round(tournament_data, "first_round")
    elif args.round == 'full':
        results = predictor.simulate_full_tournament(tournament_data)
    
    if results:
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"outputs/tournament_predictions_{tournament_name.replace(' ', '_')}_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=4, default=str)
        
        print(f"\n💾 Results saved to: {filename}")

if __name__ == "__main__":
    main()
