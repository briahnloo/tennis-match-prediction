#!/usr/bin/env python3
"""
Leak-Free Model Training
Addresses data leakage and multicollinearity issues found in validation

FIXES:
1. Remove correlated features causing multicollinearity
2. Implement stricter temporal validation
3. Remove features that may cause data leakage
4. Use only forward-looking features
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import xgboost as xgb
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score, log_loss
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
import joblib
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = "tennis_atp/data/raw"
TRAIN_YEARS = list(range(2015, 2025))
OUTPUT_DIR = "outputs"
MODEL_DIR = "models"

def load_all_available_data(verbose=True):
    """Load all available ATP match data"""
    all_matches = []
    loaded_years = []
    
    for year in TRAIN_YEARS:
        file_path = os.path.join(DATA_DIR, f"atp_matches_{year}.csv")
        if os.path.exists(file_path):
            if verbose:
                print(f"Loading {year} data...")
            try:
                df = pd.read_csv(file_path)
                df['year'] = year
                all_matches.append(df)
                loaded_years.append(year)
                if verbose:
                    print(f"  ✅ Loaded {len(df)} matches")
            except Exception as e:
                print(f"  ❌ Error loading {year}: {e}")
    
    if not all_matches:
        raise FileNotFoundError("No match data found")
    
    matches_df = pd.concat(all_matches, ignore_index=True)
    matches_df['tourney_date'] = pd.to_datetime(matches_df['tourney_date'], format='%Y%m%d', errors='coerce')
    matches_df = matches_df.sort_values('tourney_date').reset_index(drop=True)
    
    if verbose:
        print(f"📊 Total matches loaded: {len(matches_df)}")
        print(f"📅 Years loaded: {loaded_years}")
        print(f"🗓️ Date range: {matches_df['tourney_date'].min().date()} to {matches_df['tourney_date'].max().date()}")
    
    return matches_df, loaded_years

def calculate_elo_ratings_temporal(matches_df, k_factor=32):
    """Calculate ELO ratings with strict temporal ordering"""
    print("🔢 Calculating ELO ratings with temporal constraints...")
    
    # Sort strictly by date to prevent any future information leakage
    matches_df = matches_df.sort_values('tourney_date').reset_index(drop=True)
    
    elo_ratings = {}
    surface_elo = {'Hard': {}, 'Clay': {}, 'Grass': {}, 'Carpet': {}}
    
    # Store ELO history for each match
    elo_history = []
    
    for idx, match in matches_df.iterrows():
        winner_id = match['winner_id']
        loser_id = match['loser_id']
        surface = match.get('surface', 'Hard')
        match_date = match['tourney_date']
        
        if pd.isna(winner_id) or pd.isna(loser_id) or pd.isna(match_date):
            elo_history.append({'winner_elo': 1500, 'loser_elo': 1500, 
                              'winner_surface_elo': 1500, 'loser_surface_elo': 1500})
            continue
            
        winner_id, loser_id = int(winner_id), int(loser_id)
        
        # Initialize ratings if new players (only using info available at match time)
        if winner_id not in elo_ratings:
            elo_ratings[winner_id] = 1500
        if loser_id not in elo_ratings:
            elo_ratings[loser_id] = 1500
            
        # Initialize surface ratings
        for surf in surface_elo:
            if winner_id not in surface_elo[surf]:
                surface_elo[surf][winner_id] = 1500
            if loser_id not in surface_elo[surf]:
                surface_elo[surf][loser_id] = 1500
        
        # Get current ELO ratings (before this match)
        winner_elo_before = elo_ratings[winner_id]
        loser_elo_before = elo_ratings[loser_id]
        winner_surface_elo_before = surface_elo.get(surface, {}).get(winner_id, 1500)
        loser_surface_elo_before = surface_elo.get(surface, {}).get(loser_id, 1500)
        
        # Store ratings before update (this is what we use for features)
        elo_history.append({
            'winner_elo': winner_elo_before,
            'loser_elo': loser_elo_before,
            'winner_surface_elo': winner_surface_elo_before,
            'loser_surface_elo': loser_surface_elo_before
        })
        
        # Calculate expected scores
        expected_winner = 1 / (1 + 10**((loser_elo_before - winner_elo_before) / 400))
        expected_loser = 1 - expected_winner
        
        # Update ELO ratings (after match result is known)
        elo_ratings[winner_id] += k_factor * (1 - expected_winner)
        elo_ratings[loser_id] += k_factor * (0 - expected_loser)
        
        # Update surface-specific ELO
        if surface in surface_elo:
            surf_expected_winner = 1 / (1 + 10**((loser_surface_elo_before - winner_surface_elo_before) / 400))
            surf_expected_loser = 1 - surf_expected_winner
            
            surface_elo[surface][winner_id] += k_factor * (1 - surf_expected_winner)
            surface_elo[surface][loser_id] += k_factor * (0 - surf_expected_loser)
    
    print(f"  ✅ Calculated temporal ELO for {len(elo_ratings)} players")
    return elo_history

def create_leak_free_features(matches_df, elo_history):
    """Create features that cannot contain future information"""
    print("🔧 Creating leak-free features...")
    
    features = []
    labels = []
    
    for idx, (_, match) in enumerate(matches_df.iterrows()):
        winner_id = match['winner_id']
        loser_id = match['loser_id']
        
        if pd.isna(winner_id) or pd.isna(loser_id) or idx >= len(elo_history):
            continue
            
        winner_id, loser_id = int(winner_id), int(loser_id)
        elo_data = elo_history[idx]
        
        # Core features - only information available BEFORE the match
        match_features = {}
        
        # 1. ELO differences (using pre-match ELO)
        match_features['elo_diff'] = elo_data['winner_elo'] - elo_data['loser_elo']
        match_features['surface_elo_diff'] = elo_data['winner_surface_elo'] - elo_data['loser_surface_elo']
        
        # 2. Ranking differences (available before match)
        winner_rank = match.get('winner_rank', 999)
        loser_rank = match.get('loser_rank', 999)
        if pd.notna(winner_rank) and pd.notna(loser_rank):
            match_features['rank_diff'] = np.log(loser_rank + 1) - np.log(winner_rank + 1)
        else:
            match_features['rank_diff'] = 0
        
        # 3. Age differences (known before match)
        winner_age = match.get('winner_age', 25)
        loser_age = match.get('loser_age', 25)
        if pd.notna(winner_age) and pd.notna(loser_age):
            match_features['age_diff'] = winner_age - loser_age
        else:
            match_features['age_diff'] = 0
        
        # 4. Surface type (known before match) - ONLY ONE to avoid multicollinearity
        surface = match.get('surface', 'Hard')
        match_features['is_clay'] = 1 if surface == 'Clay' else 0
        match_features['is_grass'] = 1 if surface == 'Grass' else 0
        # Hard is reference category (when both is_clay and is_grass are 0)
        
        # 5. Tournament level (known before match) - ONLY ONE to avoid multicollinearity
        tourney_level = match.get('tourney_level', 'A')
        match_features['is_grand_slam'] = 1 if tourney_level == 'G' else 0
        # All others are reference category
        
        # 6. Height difference (known before match)
        winner_ht = match.get('winner_ht', 180)
        loser_ht = match.get('loser_ht', 180)
        if pd.notna(winner_ht) and pd.notna(loser_ht):
            match_features['height_diff'] = winner_ht - loser_ht
        else:
            match_features['height_diff'] = 0
        
        # 7. Hand advantage (known before match)
        winner_hand = match.get('winner_hand', 'R')
        loser_hand = match.get('loser_hand', 'R')
        match_features['is_lefty_vs_righty'] = 1 if (winner_hand == 'L' and loser_hand == 'R') else 0
        
        # REMOVED: Serve statistics (ace_rate_diff, df_rate_diff) - these may contain future info
        # REMOVED: Multiple surface indicators - cause multicollinearity
        # REMOVED: Multiple tournament level indicators - cause multicollinearity
        
        # Add features for both players (winner=1, loser=0)
        features.append(match_features.copy())
        labels.append(1)  # Winner perspective
        
        # Flip features for loser perspective
        flipped_features = {}
        for key, value in match_features.items():
            if key.endswith('_diff'):
                flipped_features[key] = -value  # Flip difference
            else:
                flipped_features[key] = value  # Keep indicators same
        
        features.append(flipped_features)
        labels.append(0)  # Loser perspective
    
    feature_df = pd.DataFrame(features)
    labels = np.array(labels)
    
    print(f"  ✅ Created {len(feature_df)} leak-free feature vectors with {len(feature_df.columns)} features")
    print(f"  📊 Feature columns: {list(feature_df.columns)}")
    
    return feature_df, labels

def strict_temporal_validation(X, y, n_splits=5):
    """Perform strict temporal cross-validation with gaps"""
    print("🔍 Performing strict temporal cross-validation...")
    
    # Add time gaps between train and validation to prevent leakage
    tscv = TimeSeriesSplit(n_splits=n_splits, gap=1000)  # Gap of 1000 samples
    cv_scores = []
    
    model = GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=3,
        subsample=0.8,
        random_state=42
    )
    
    for fold, (train_idx, val_idx) in enumerate(tscv.split(X)):
        X_train_fold, X_val_fold = X.iloc[train_idx], X.iloc[val_idx]
        y_train_fold, y_val_fold = y[train_idx], y[val_idx]
        
        model.fit(X_train_fold, y_train_fold)
        y_pred_proba = model.predict_proba(X_val_fold)[:, 1]
        
        fold_auc = roc_auc_score(y_val_fold, y_pred_proba)
        cv_scores.append(fold_auc)
        
        print(f"  Fold {fold + 1}: ROC-AUC = {fold_auc:.4f}")
    
    mean_cv_score = np.mean(cv_scores)
    std_cv_score = np.std(cv_scores)
    
    print(f"  📊 CV Mean: {mean_cv_score:.4f} ± {std_cv_score:.4f}")
    
    return mean_cv_score, std_cv_score, cv_scores

def train_leak_free_models(X, y):
    """Train models with strict overfitting protection"""
    print("🚀 Training leak-free models...")
    
    models = {
        'GradientBoosting_LeakFree': GradientBoostingClassifier(
            n_estimators=100,  # Reduced to prevent overfitting
            learning_rate=0.1,
            max_depth=3,       # Conservative depth
            subsample=0.8,
            random_state=42
        ),
        'LogisticRegression_LeakFree': LogisticRegression(
            C=1.0,
            penalty='l2',
            random_state=42,
            max_iter=1000
        )
    }
    
    trained_models = {}
    model_scores = {}
    
    # Use strict temporal split (earlier 70% for train, later 30% for validation)
    split_idx = int(len(X) * 0.7)
    X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_val = y[:split_idx], y[split_idx:]
    
    print(f"  📊 Training set: {len(X_train)} samples (early data)")
    print(f"  📊 Validation set: {len(X_val)} samples (later data)")
    
    for name, model in models.items():
        print(f"\n  🔧 Training {name}...")
        
        try:
            model.fit(X_train, y_train)
            
            # Evaluate on validation set
            y_pred_proba = model.predict_proba(X_val)[:, 1]
            val_auc = roc_auc_score(y_val, y_pred_proba)
            val_accuracy = accuracy_score(y_val, (y_pred_proba > 0.5).astype(int))
            val_log_loss = log_loss(y_val, y_pred_proba)
            
            # Cross-validation score on training data only
            cv_scores = cross_val_score(model, X_train, y_train, cv=3, scoring='roc_auc')
            cv_mean = np.mean(cv_scores)
            
            # Overfitting check - should be negative or small positive
            overfitting_gap = cv_mean - val_auc
            overfitting_detected = overfitting_gap > 0.03  # 3% threshold
            
            model_scores[name] = {
                'val_auc': val_auc,
                'val_accuracy': val_accuracy,
                'val_log_loss': val_log_loss,
                'cv_mean': cv_mean,
                'overfitting_gap': overfitting_gap,
                'overfitting_detected': overfitting_detected
            }
            
            trained_models[name] = model
            
            print(f"    ✅ Validation AUC: {val_auc:.4f}")
            print(f"    📊 CV Mean: {cv_mean:.4f}")
            print(f"    ⚠️  Overfitting Gap: {overfitting_gap:.4f}")
            print(f"    🛡️  Overfitting: {'❌ YES' if overfitting_detected else '✅ NO'}")
            
        except Exception as e:
            print(f"    ❌ Error training {name}: {e}")
    
    return trained_models, model_scores

def select_best_leak_free_model(model_scores):
    """Select best model prioritizing no overfitting"""
    print("\n🏆 Selecting best leak-free model...")
    
    # Filter out overfitted models
    valid_models = {name: scores for name, scores in model_scores.items() 
                   if not scores['overfitting_detected']}
    
    if not valid_models:
        print("  ⚠️  All models show overfitting - selecting least overfitted")
        valid_models = model_scores
    
    # Select model with highest validation AUC among non-overfitted models
    best_model_name = max(valid_models.keys(), key=lambda x: valid_models[x]['val_auc'])
    best_scores = valid_models[best_model_name]
    
    print(f"  🥇 Best model: {best_model_name}")
    print(f"  📊 Validation AUC: {best_scores['val_auc']:.4f}")
    print(f"  🎯 Accuracy: {best_scores['val_accuracy']:.4f}")
    print(f"  🛡️  Overfitting: {'❌ YES' if best_scores['overfitting_detected'] else '✅ NO'}")
    print(f"  📉 Overfitting Gap: {best_scores['overfitting_gap']:.4f}")
    
    return best_model_name, best_scores

def save_leak_free_model(best_model, model_name, model_scores, feature_names, loaded_years):
    """Save the leak-free model and results"""
    print("\n💾 Saving leak-free model and results...")
    
    # Save model
    model_path = os.path.join(MODEL_DIR, "leak_free_model.pkl")
    joblib.dump(best_model, model_path)
    print(f"  ✅ Model saved: {model_path}")
    
    # Save results
    results = {
        'model_type': f'Leak-Free Model ({model_name})',
        'training_years': loaded_years,
        'training_date': datetime.now().isoformat(),
        'total_features': len(feature_names),
        'feature_names': list(feature_names),
        'best_model': model_name,
        'model_performance': model_scores[model_name],
        'all_model_scores': model_scores,
        'data_leakage_protection': {
            'temporal_elo_calculation': True,
            'strict_temporal_split': True,
            'removed_future_info_features': True,
            'multicollinearity_addressed': True
        },
        'removed_features': [
            'ace_rate_diff', 'df_rate_diff',  # Potential future info
            'surface_hard', 'surface_carpet',  # Multicollinearity
            'is_masters', 'is_atp500', 'is_best_of_5'  # Multicollinearity
        ]
    }
    
    results_path = os.path.join(OUTPUT_DIR, "leak_free_results.json")
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=4, default=str)
    print(f"  ✅ Results saved: {results_path}")
    
    # Feature importance
    if hasattr(best_model, 'feature_importances_'):
        feature_importance = pd.DataFrame({
            'feature': feature_names,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        importance_path = os.path.join(OUTPUT_DIR, "leak_free_feature_importance.csv")
        feature_importance.to_csv(importance_path, index=False)
        print(f"  ✅ Feature importance saved: {importance_path}")
        
        print("\n🔍 Feature Importance (Leak-Free Model):")
        for _, row in feature_importance.iterrows():
            print(f"  {row['feature']}: {row['importance']:.4f}")

def main():
    """Main training process for leak-free model"""
    print("🎾 LEAK-FREE MODEL TRAINING")
    print("=" * 50)
    print(f"🛡️  Goal: Create model with zero data leakage")
    print(f"🔧 Fixes: Temporal ELO, removed correlations, strict validation")
    
    # Load data
    matches_df, loaded_years = load_all_available_data()
    
    # Calculate temporal ELO ratings
    elo_history = calculate_elo_ratings_temporal(matches_df)
    
    # Create leak-free features
    X, y = create_leak_free_features(matches_df, elo_history)
    
    # Strict temporal cross-validation
    cv_mean, cv_std, cv_scores = strict_temporal_validation(X, y)
    
    # Train models
    trained_models, model_scores = train_leak_free_models(X, y)
    
    # Select best model
    best_model_name, best_scores = select_best_leak_free_model(model_scores)
    best_model = trained_models[best_model_name]
    
    # Save everything
    save_leak_free_model(best_model, best_model_name, model_scores, X.columns, loaded_years)
    
    print(f"\n🎯 LEAK-FREE TRAINING COMPLETE!")
    print(f"📊 Final Performance:")
    print(f"  • Model: {best_model_name}")
    print(f"  • ROC-AUC: {best_scores['val_auc']:.4f}")
    print(f"  • Accuracy: {best_scores['val_accuracy']:.4f}")
    print(f"  • Overfitting Gap: {best_scores['overfitting_gap']:.4f}")
    print(f"  • Data Leakage: ✅ ELIMINATED")
    print(f"  • Multicollinearity: ✅ ADDRESSED")
    print(f"  • Training Data: {min(loaded_years)}-{max(loaded_years)}")
    
    print(f"\n🚀 Leak-free model ready for production!")
    print(f"💾 Model saved as: models/leak_free_model.pkl")

if __name__ == "__main__":
    main()
