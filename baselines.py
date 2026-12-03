"""Score simple baselines on the same temporal split as train_leak_free_model.py.

The model has to beat these to be worth anything: ranking alone, Elo alone,
and a logistic regression on ranking and Elo together.
"""
import contextlib
import io

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score

from train_leak_free_model import (
    calculate_elo_ratings_temporal,
    create_leak_free_features,
    load_all_available_data,
)

with contextlib.redirect_stdout(io.StringIO()):
    matches, _ = load_all_available_data(verbose=False)
    elo_history = calculate_elo_ratings_temporal(matches)
    X, y = create_leak_free_features(matches, elo_history)

split = int(len(X) * 0.7)
X_train, y_train = X.iloc[:split], y[:split]
X_val, y_val = X.iloc[split:], y[split:]
print(f"validation rows: {len(X_val)}")

for feature in ["rank_diff", "elo_diff", "surface_elo_diff"]:
    score = X_val[feature].to_numpy()
    auc = roc_auc_score(y_val, score)
    acc = accuracy_score(y_val, (score > 0).astype(int))
    print(f"{feature:<26} AUC {auc:.4f}  accuracy {acc:.4f}")

cols = ["rank_diff", "elo_diff"]
lr = LogisticRegression(max_iter=2000).fit(X_train[cols], y_train)
proba = lr.predict_proba(X_val[cols])[:, 1]
print(f"{'logistic: rank + Elo':<26} AUC {roc_auc_score(y_val, proba):.4f}  "
      f"accuracy {accuracy_score(y_val, (proba > 0.5).astype(int)):.4f}")
