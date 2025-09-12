# 📝 Match Upload Guide

## Quick Start

Run the tournament predictor:
```bash
python predict_tournament.py
```

## Upload Options

When entering matches, you'll see two options:

### Option 1: Enter matches one by one
- Enter each match individually
- Format: `Player A vs Player B`
- Press Enter with empty line to finish

### Option 2: Paste a list of matches ⭐ NEW!
Perfect for your tournament format! Just paste your match list like this:

```
Alexander Zverev vs Alejandro Tabilo
Elmer Møller vs Tommy Paul
Roberto Bautista Agut vs Johannus Fearnley
Gaël Monfils vs Roman Safiullin
Nuno Borges vs Brandon Holt
Christopher O'Connell vs Alex de Minaur
Stefanos Tsitsipas vs Alexandre Müller
Lorenzo Sonego vs Tristan Schoolkate
```

## Features

✅ **Automatic parsing** - Handles empty lines and formatting  
✅ **Player name normalization** - Fixes common name variations  
✅ **Validated predictions** - Uses leak-free model (77.34% ROC-AUC)  
✅ **Confidence filtering** - Skips low-confidence predictions  
✅ **Detailed output** - Shows key factors and guarantees  

## Example Session

```
🎾 TOURNAMENT PREDICTOR
==============================

📋 SELECT TOURNAMENT:
Tournament: Australian Open

🎾 ENTER MATCHES FOR Australian Open
==================================================

📋 MATCH INPUT OPTIONS:
1. Enter matches one by one
2. Paste a list of matches

Choose option (1 or 2): 2

📝 PASTE YOUR MATCH LIST:
[Paste your matches here]
[Press Enter twice when done]

🔍 Parsing 8 lines...
✅ Line 1: Alexander Zverev vs Alejandro Tabilo
✅ Line 2: Elmer Møller vs Tommy Paul
...

✅ Tournament setup complete!
📊 Total matches entered: 8

🎯 Making predictions...
```

## Supported Tournaments

- **Grand Slams**: Australian Open, French Open, Wimbledon, US Open
- **Masters 1000**: Indian Wells, Miami, Monte Carlo, Madrid, Rome, Canada, Cincinnati, Shanghai, Paris
- **ATP 500**: Rotterdam, Dubai, Barcelona, Queens Club, Hamburg, Washington, etc.
- **ATP 250**: Adelaide, Auckland, Montpellier, Marseille, Buenos Aires, etc.

Total: **62 tournaments** supported!

## Model Information

🛡️ **Validation Guarantees:**
- ✅ Zero data leakage
- ✅ No multicollinearity  
- ✅ Temporally validated
- ✅ Conservative features only

📊 **Performance:**
- ROC-AUC: 77.34%
- Accuracy: 69.77%
- Features: 9 leak-free features
- Data: 2015-2024 ATP matches
