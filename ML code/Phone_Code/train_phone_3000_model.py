"""Train dual-mode CatBoost models on KumarXAI/used-smartphone-price-3000."""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold

REPO_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = REPO_ROOT / "raw_data" / "Phone" / "used_smartphone_price_3000.csv"
OUTPUT_MODEL_PATH = REPO_ROOT / "backend" / "phone_price_prediction_model_second.pkl"

BASE_FEATURES = [
    "brand",
    "model",
    "launch_year",
    "age_years",
    "ram_gb",
    "storage_gb",
    "display_hz",
    "battery_health_pct",
    "camera_mp",
    "condition",
    "screen_crack",
    "box",
    "charger",
    "invoice",
    "warranty",
    "network",
    "repair_history",
]

WITH_PRICE_FEATURES = [*BASE_FEATURES, "launch_price_inr"]

CAT_FEATURES = [
    "brand",
    "model",
    "condition",
    "screen_crack",
    "box",
    "charger",
    "invoice",
    "warranty",
    "network",
    "repair_history",
]


def prepare_dataframe() -> pd.DataFrame:
    df = pd.read_csv(DATASET_PATH)
    df["repair_history"] = df["repair_history"].fillna("None").astype(str)
    for col in CAT_FEATURES:
        df[col] = df[col].astype(str)
    return df


def build_regressor() -> CatBoostRegressor:
    return CatBoostRegressor(
        iterations=450,
        learning_rate=0.06,
        depth=6,
        l2_leaf_reg=3,
        loss_function="RMSE",
        random_seed=42,
        thread_count=4,
        verbose=0,
        allow_writing_files=False,
    )


def evaluate_cv(X: pd.DataFrame, y_log: pd.Series, n_splits: int = 3) -> dict[str, float]:
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
    oof_log_preds = np.zeros(len(X), dtype=float)

    for train_idx, val_idx in kf.split(X):
        model = build_regressor()
        model.fit(X.iloc[train_idx], y_log.iloc[train_idx], cat_features=CAT_FEATURES)
        oof_log_preds[val_idx] = model.predict(X.iloc[val_idx])

    actual_inr = np.exp(y_log.to_numpy())
    pred_inr = np.exp(oof_log_preds)
    log_residuals = y_log.to_numpy() - oof_log_preds

    return {
        "r2_inr": float(r2_score(actual_inr, pred_inr)),
        "r2_log": float(r2_score(y_log.to_numpy(), oof_log_preds)),
        "mae_inr": float(mean_absolute_error(actual_inr, pred_inr)),
        "rmse_inr": float(np.sqrt(mean_squared_error(actual_inr, pred_inr))),
        "log_residual_std": float(np.std(log_residuals)),
    }


def main() -> None:
    df = prepare_dataframe()
    y_log = np.log(df["estimated_resale_price_inr"].astype(float))
    y_launch_log = np.log(df["launch_price_inr"].astype(float))

    X_base = df[BASE_FEATURES].copy()
    X_with_price = df[WITH_PRICE_FEATURES].copy()

    print(f"Training phone models on {len(df)} rows...", flush=True)
    metrics_without_price = evaluate_cv(X_base, y_log)
    print(f"  Without launch_price_inr -> {metrics_without_price}", flush=True)

    metrics_with_price = evaluate_cv(X_with_price, y_log)
    print(f"  With launch_price_inr    -> {metrics_with_price}", flush=True)

    without_price_model = build_regressor()
    without_price_model.fit(X_base, y_log, cat_features=CAT_FEATURES)

    with_price_model = build_regressor()
    with_price_model.fit(X_with_price, y_log, cat_features=CAT_FEATURES)

    launch_price_model = build_regressor()
    launch_price_model.fit(X_base, y_launch_log, cat_features=CAT_FEATURES)

    bundle = {
        "model_version": "phone_hf_3000_catboost_v1",
        "target": "log_estimated_resale_price_inr",
        "base_features": BASE_FEATURES,
        "with_price_features": WITH_PRICE_FEATURES,
        "cat_features": CAT_FEATURES,
        "without_price_model": without_price_model,
        "with_price_model": with_price_model,
        "launch_price_model": launch_price_model,
        "without_price_interval_half_width": round(
            1.5 * metrics_without_price["log_residual_std"], 4
        ),
        "with_price_interval_half_width": round(
            1.5 * metrics_with_price["log_residual_std"], 4
        ),
        "metrics": {
            "without_launch_price_inr": metrics_without_price,
            "with_launch_price_inr": metrics_with_price,
        },
    }

    joblib.dump(bundle, OUTPUT_MODEL_PATH, compress=3)
    print(f"Saved phone model bundle to {OUTPUT_MODEL_PATH}", flush=True)


if __name__ == "__main__":
    main()
