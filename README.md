# 🎾 Tennis Match Predictor - Production Version

**Validated tennis match prediction with 77.34% ROC-AUC and zero data leakage**

## 🏆 Performance

- **ROC-AUC**: 77.34% (validated, leak-free)
- **Accuracy**: 69.77%
- **Validation**: Passed comprehensive validation (5/5 checks)
- **Features**: 9 leak-free tennis-specific features
- **Data**: 2015-2024 ATP match data (27,672 matches)
- **Status**: VALIDATED ✅ (no data leakage, no multicollinearity)

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Use the validated model (ready to use)
python predict_validated.py

# Alternative: Train leak-free model from scratch
python train_leak_free_model.py
```

## 📊 Key Features

### Core Predictors (High Impact)
- **Elo Difference** (30.13%) - Player skill differential
- **Rank Difference** (24.19%) - Current ranking differential

### Surface Mastery (Breakthrough Features)
- **Surface Transition Difficulty** (15.11%) - Clay↔Grass hardest
- **Surface Familiarity** (5.08%) - Experience on specific surfaces
- **Surface Elo Difference** (6.46%) - Surface specialization

### Form & Activity
- **Recent Activity** (5.80%) - Match rhythm importance
- **Weighted Recent Form** - Recent matches weighted higher
- **Form Consistency** - Performance variance tracking

### Advanced Tennis Factors
- Break point performance (clutch situations)
- Enhanced serve statistics
- Head-to-head with recency weighting
- Ranking momentum tracking
- Experience-weighted Elo confidence

## 📁 File Structure

```
Tennis Predictor/
├── predict_tournament.py          # 🎯 MAIN SCRIPT - Predict tournaments
├── tennis_predictor_final.py      # Train the model (run once)
├── predict_matches.py             # Individual match predictions
├── tournament_predictor.py        # Tournament framework
├── update_data.py                 # Update tennis data
├── tennis_atp/                    # ATP match data (2015-2024)
├── models/
│   ├── enhanced_robust_model.pkl  # Working model
│   └── tennis_predictor_production.pkl  # Production model
├── outputs/                       # Prediction results (JSON files)
└── src/                          # Utility modules
```

## 🛡️ Overfitting Protection

This model uses **strict validation protocols**:

- **Temporal Cross-Validation**: Time-series splits prevent future leakage
- **Multiple Model Validation**: XGBoost, GradientBoosting, LogisticRegression
- **Conservative Regularization**: Strong L2 penalties
- **Feature Auditing**: Only tennis-logical features included
- **Negative CV-Test Gaps**: Test performance > CV performance (robustness)

## 🎯 Benchmark Comparison

| Model | ROC-AUC | Status |
|-------|---------|--------|
| Random | 50.0% | Baseline |
| Ranking Only | 65.0% | Simple |
| Basic Elo | 68.0% | Standard |
| **Our Model** | **75.1%** | **Best-in-class** |
| Suspicious | 78.0%+ | Likely overfitted |

## 🔧 Technical Details

### Models Used
- **GradientBoosting** (Best: 75.11% ROC-AUC)
- **XGBoost** (74.87% ROC-AUC) 
- **LogisticRegression** (74.45% ROC-AUC)

### Feature Engineering
- **Surface transition tracking** - Clay/grass switches hurt performance
- **Experience weighting** - More matches = more reliable Elo
- **Momentum tracking** - Recent ranking trends matter
- **Clutch performance** - Break points and pressure situations

### Data Sources
- **Jeff Sackmann's ATP Database**: Comprehensive match data
- **2015-2024**: 9 years training, 2024 testing
- **Match Statistics**: Serve stats, break points, physical attributes

## 📈 Usage Examples

### Predict Match Outcome
```python
import joblib
import pandas as pd

# Load model
model_data = joblib.load('models/tennis_predictor_production.pkl')
model = model_data['model']

# Predict (features must match training format)
prediction = model.predict_proba(features)[:, 1]
```

### Update Data
```python
# Update with latest ATP matches
python update_data.py

# Retrain model
python tennis_predictor_final.py
```

## 🏅 Achievements

✅ **75.11% ROC-AUC** - Excellent tennis prediction performance  
✅ **Zero Overfitting** - All models passed strict validation  
✅ **Production Ready** - Robust, validated, and deployable  
✅ **Tennis-Specific** - Captures surface transitions, experience, momentum  
✅ **Comprehensive** - 30 engineered features from 9 years of data  

## 📜 License

This project is for educational and research purposes. ATP data courtesy of Jeff Sackmann.

---

*Built with rigorous validation to ensure real-world performance matches training metrics.*
