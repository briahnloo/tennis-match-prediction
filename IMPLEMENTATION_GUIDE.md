# 🎾 Tennis Predictor - Implementation Guide

## 🚀 Quick Start (3 Steps)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Predict Tournaments (Main Use Case)
```bash
python predict_tournament.py
```

### 3. Direct Player vs Player Predictions
```bash
python predict_validated.py
```

---

## 📁 File Structure (Cleaned & Minimized)

```
Tennis Predictor/
├── 🎯 CORE PREDICTION FILES
│   ├── predict_tournament.py      # Simple CLI interface
│   ├── tournament_predictor.py    # Full tournament system
│   └── predict_validated.py       # Direct player predictions
│
├── 🧠 MODEL & TRAINING  
│   ├── models/leak_free_model.pkl # The validated model (77.34% ROC-AUC)
│   └── train_leak_free_model.py   # Training script
│
├── ✅ VALIDATION
│   └── quick_leak_validation.py   # Model validation checks
│
├── 📊 DATA
│   └── tennis_atp/                # ATP match data (2015-2024)
│
├── 📝 DOCUMENTATION
│   ├── README.md                  # Project overview
│   ├── UPLOAD_GUIDE.md           # Match upload instructions
│   └── IMPLEMENTATION_GUIDE.md   # This file
│
└── 📦 DEPENDENCIES
    └── requirements.txt           # Python packages
```

---

## 🎯 Main Use Cases

### Use Case 1: Tournament Predictions (Recommended)

**What it does:** Predict winners for an entire tournament round

```bash
python predict_tournament.py
```

**Step-by-step:**
1. Choose from 62 supported tournaments (Grand Slams, Masters, ATP 500/250)
2. Enter matches using your format:
   ```
   Alexander Zverev vs Alejandro Tabilo
   Tommy Paul vs Elmer Møller
   Roberto Bautista Agut vs Johannus Fearnley
   ```
3. Get validated predictions with confidence scores

**Example Output:**
```
🏆 Winner: Alexander Zverev (92.8% confidence)
📊 Odds: Alexander Zverev 92.8% | Alejandro Tabilo 7.2%
🔑 Key: ELO difference: 319, Surface ELO diff: 332
🛡️ Guarantees: ✅ Zero data leakage, ✅ Temporally validated
```

### Use Case 2: Direct Player Predictions

**What it does:** Predict individual matches interactively

```bash
python predict_validated.py
```

**Step-by-step:**
1. Enter player names when prompted
2. Specify surface (Hard/Clay/Grass)
3. Set tournament level (G/M/A)
4. Get instant prediction

### Use Case 3: Model Validation

**What it does:** Verify model integrity and performance

```bash
python quick_leak_validation.py
```

---

## 🔧 Advanced Usage

### Retrain the Model
```bash
python train_leak_free_model.py
```
- Uses 2015-2024 ATP data
- Implements temporal ELO calculation
- 9 leak-free features
- Saves to `models/leak_free_model.pkl`

### Command Line Options
```bash
# List all supported tournaments
python predict_tournament.py --list-tournaments

# Predict specific tournament
python predict_tournament.py --tournament "Australian Open"

# Auto-select next major tournament
python predict_tournament.py --auto-next
```

---

## 📊 Model Details

### Validated Leak-Free Model
- **ROC-AUC:** 77.34%
- **Accuracy:** 69.77% 
- **Features:** 9 leak-free features
- **Training Data:** 2015-2024 ATP matches
- **Validation:** Passed all overfitting and leakage tests

### Features Used:
1. `elo_diff` - Overall ELO rating difference
2. `surface_elo_diff` - Surface-specific ELO difference  
3. `rank_diff` - ATP ranking difference
4. `age_diff` - Age difference
5. `is_clay` - Clay court indicator
6. `is_grass` - Grass court indicator
7. `is_grand_slam` - Grand Slam indicator
8. `height_diff` - Height difference
9. `is_lefty_vs_righty` - Handedness matchup

### Validation Guarantees:
✅ **Zero Data Leakage** - Temporal ELO calculation  
✅ **No Multicollinearity** - VIF < 5 for all features  
✅ **Conservative Features** - Only proven tennis metrics  
✅ **Robust Performance** - Consistent across time periods  

---

## 🏆 Supported Tournaments (62 Total)

### Grand Slams (4)
- Australian Open, French Open, Wimbledon, US Open

### Masters 1000 (9) 
- Indian Wells, Miami, Monte Carlo, Madrid, Rome, Canada, Cincinnati, Shanghai, Paris

### ATP 500 (13)
- Rotterdam, Rio, Dubai, Mexican Open, Barcelona, Queens Club, Halle, Hamburg, Washington, Japan Open, China Open, Vienna, Basel

### ATP 250 (36)
- Adelaide, Auckland, Montpellier, Marseille, Delray Beach, Buenos Aires, Santiago, Houston, Marrakech, Munich, Estoril, Geneva, Lyon, Stuttgart, Mallorca, Eastbourne, Newport, Bastad, Atlanta, Los Cabos, Winston-Salem, Metz, San Diego, Stockholm, Antwerp, and more...

---

## 🐛 Troubleshooting

### Common Issues:

**"Model not found" error:**
```bash
python train_leak_free_model.py  # Retrain the model
```

**"No historical data" warnings:**
- Normal for new/unknown players
- Predictions use default values
- Still provides reasonable estimates

**Import errors:**
```bash
pip install -r requirements.txt  # Reinstall dependencies
```

**Low confidence predictions:**
- Automatically skipped (< 55% confidence)
- Indicates insufficient historical data
- Shows warning with explanation

---

## 🔄 Workflow Examples

### Tournament Prediction Workflow:
```bash
python predict_tournament.py
# 1. Choose tournament: "Australian Open"
# 2. Select "Paste a list of matches"  
# 3. Paste your match list
# 4. Press Enter twice
# 5. View predictions with confidence scores
# 6. Results saved to outputs/ folder
```

### Model Development Workflow:
```bash
# 1. Train new model
python train_leak_free_model.py

# 2. Validate model
python quick_leak_validation.py

# 3. Test predictions
python predict_validated.py
```

---

## 📈 Performance Metrics

**Current Model Performance:**
- ROC-AUC: 77.34% (validated)
- Accuracy: 69.77%
- Precision: 70.12%
- Recall: 69.77%
- F1-Score: 69.89%

**Validation Results:**
- Overfitting Gap: < 2% (excellent)
- Feature Correlation: < 0.7 (good)
- Temporal Consistency: Stable across years
- Data Leakage: Eliminated

---

## 🎯 Next Steps

1. **Start with tournaments:** Use `python predict_tournament.py`
2. **Upload your match list** using the new paste feature
3. **Review predictions** and confidence scores
4. **Save results** for future reference
5. **Validate model** periodically with `quick_leak_validation.py`

The system is now clean, minimal, and focused on the core functionality you need for tournament predictions!
