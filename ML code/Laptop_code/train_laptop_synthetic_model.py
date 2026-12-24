"""Train dual-mode CatBoost models on laptop_used_price_dataset_synthetic.csv
with component-level Indian MSRP pricing, CPU & SSD generation sensitivity,
modern Gaming GPUs, Ryzen 9, up to 128GB RAM / 4TB SSD, and Apple Silicon (M1-M4)."""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold

REPO_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = REPO_ROOT / "raw_data" / "Laptop" / "laptop_used_price_dataset_synthetic.csv"
OUTPUT_MODEL_PATH = REPO_ROOT / "backend" / "laptop_price_prediction_model.pkl"

BASE_FEATURES = [
    "brand",
    "model",
    "laptop_type",
    "cpu_vendor",
    "cpu_family",
    "cpu_generation",
    "ram_gb",
    "storage_type",
    "ssd_gb",
    "ssd_gen",
    "hdd_gb",
    "gpu_brand",
    "has_dedicated_gpu",
    "gpu_raw",
    "screen_inches",
    "os",
    "age_years",
    "condition",
    "battery_health_pct",
    "has_charger",
    "has_bill",
    "warranty_months_left",
]

WITH_PRICE_FEATURES = [*BASE_FEATURES, "price_new_inr"]

CAT_FEATURES = [
    "brand",
    "model",
    "laptop_type",
    "cpu_vendor",
    "cpu_family",
    "storage_type",
    "ssd_gen",
    "gpu_brand",
    "gpu_raw",
    "os",
    "condition",
]

BOOL_FEATURES = ["has_dedicated_gpu", "has_charger", "has_bill"]

GPU_MSRP_ADDON = {
    "Intel HD Graphics 620": 0,
    "Intel UHD Graphics 620": 500,
    "Intel Iris Plus Graphics 640": 2500,
    "AMD Radeon Graphics": 2000,
    "Nvidia GeForce MX150": 8000,
    "Nvidia GeForce GTX 1050": 14000,
    "AMD Radeon RX 560": 14000,
    "Nvidia GeForce GTX 1650": 18000,
    "Nvidia GeForce RTX 3050": 27000,
    "Nvidia GeForce RTX 3060": 38000,
    "Nvidia GeForce RTX 4050": 45000,
    "Nvidia GeForce RTX 4060": 58000,
}

RAM_MSRP_ADDON = {
    4: -4000,
    8: 0,
    12: 3500,
    16: 7000,
    24: 13000,
    32: 19000,
    36: 23000,
    48: 31000,
    64: 42000,
    96: 62000,
    128: 82000,
}

SSD_MSRP_ADDON = {
    0: -3000,
    128: -1500,
    256: 0,
    512: 4500,
    1024: 10500,
    2048: 22000,
    4096: 44000,
}

SSD_GEN_ADDON = {
    "None": 0,
    "SATA SSD": 0,
    "NVMe Gen 3": 2000,
    "NVMe Gen 4": 5000,
    "NVMe Gen 5": 11000,
}

SSD_GEN_TECH_MULT = {
    "None": 0.96,
    "SATA SSD": 0.95,
    "NVMe Gen 3": 1.00,
    "NVMe Gen 4": 1.04,
    "NVMe Gen 5": 1.08,
}

HDD_MSRP_ADDON = {0: 0, 500: 2000, 1000: 3800, 2000: 7000}

MODEL_PREMIUM = {
    "XPS 13": 16000,
    "ThinkPad T480": 11000,
    "EliteBook 840": 11000,
    "Envy 13": 9000,
    "ZenBook 14": 9000,
    "Legion Y540": 8000,
    "TUF Gaming": 6000,
    "Nitro 5": 4000,
    "GF63": 5000,
    "GL63": 7000,
    "Latitude 5490": 6000,
    "ProBook 450": 5000,
    "MacBook Air": 22000,
    "MacBook Pro 13": 32000,
    "MacBook Pro 15": 44000,
}

APPLE_SILICON_SPECS = {
    "Apple M1": {
        "cpu_generation": 11,
        "tech_mult": 0.94,
        "ssd_gen": "NVMe Gen 3",
        "age_choices": [2, 3, 4, 5],
        "models": {
            "MacBook Air": {"screen": 13.3, "base_new": 89900, "rams": [8, 16], "ssds": [256, 512, 1024, 2048]},
            "MacBook Pro 13": {"screen": 13.3, "base_new": 119900, "rams": [8, 16], "ssds": [256, 512, 1024, 2048]},
            "MacBook Pro 14": {"screen": 14.2, "base_new": 159900, "rams": [16, 32, 64], "ssds": [512, 1024, 2048, 4096]},
            "MacBook Pro 16": {"screen": 16.2, "base_new": 199900, "rams": [16, 32, 64], "ssds": [512, 1024, 2048, 4096]},
        },
    },
    "Apple M2": {
        "cpu_generation": 12,
        "tech_mult": 0.99,
        "ssd_gen": "NVMe Gen 4",
        "age_choices": [1, 2, 3, 4],
        "models": {
            "MacBook Air": {"screen": 13.6, "base_new": 99900, "rams": [8, 16, 24], "ssds": [256, 512, 1024, 2048]},
            "MacBook Pro 13": {"screen": 13.3, "base_new": 129900, "rams": [8, 16, 24], "ssds": [256, 512, 1024, 2048]},
            "MacBook Pro 14": {"screen": 14.2, "base_new": 164900, "rams": [16, 32, 64, 96], "ssds": [512, 1024, 2048, 4096]},
            "MacBook Pro 16": {"screen": 16.2, "base_new": 214900, "rams": [16, 32, 64, 96], "ssds": [512, 1024, 2048, 4096]},
        },
    },
    "Apple M3": {
        "cpu_generation": 13,
        "tech_mult": 1.03,
        "ssd_gen": "NVMe Gen 4",
        "age_choices": [0, 1, 2, 3],
        "models": {
            "MacBook Air": {"screen": 13.6, "base_new": 114900, "rams": [8, 16, 24], "ssds": [256, 512, 1024, 2048]},
            "MacBook Pro 14": {"screen": 14.2, "base_new": 169900, "rams": [8, 16, 24, 36, 48, 64, 128], "ssds": [512, 1024, 2048, 4096]},
            "MacBook Pro 16": {"screen": 16.2, "base_new": 229900, "rams": [18, 24, 36, 48, 64, 128], "ssds": [512, 1024, 2048, 4096]},
        },
    },
    "Apple M4": {
        "cpu_generation": 14,
        "tech_mult": 1.06,
        "ssd_gen": "NVMe Gen 4",
        "age_choices": [0, 1, 2],
        "models": {
            "MacBook Air": {"screen": 13.6, "base_new": 119900, "rams": [16, 24, 32], "ssds": [256, 512, 1024, 2048]},
            "MacBook Pro 14": {"screen": 14.2, "base_new": 169900, "rams": [16, 24, 36, 48, 64, 128], "ssds": [512, 1024, 2048, 4096]},
            "MacBook Pro 16": {"screen": 16.2, "base_new": 249900, "rams": [24, 36, 48, 64, 128], "ssds": [512, 1024, 2048, 4096]},
        },
    },
}


def compute_cpu_base_price(cpu_family: pd.Series, cpu_gen: pd.Series) -> np.ndarray:
    gen = cpu_gen.astype(float)
    base = np.full(len(cpu_family), 42000.0)
    masks_and_formulas = [
        (cpu_family == "Core i3", 28000.0 + 1350.0 * gen),
        (cpu_family == "Core i5", 34000.0 + 2300.0 * gen),
        (cpu_family == "Core i7", 46000.0 + 3600.0 * gen),
        (cpu_family == "Core i9", 72000.0 + 6200.0 * gen),
        (cpu_family == "Ryzen 3", 30000.0 + 1700.0 * gen),
        (cpu_family == "Ryzen 5", 39000.0 + 2600.0 * gen),
        (cpu_family == "Ryzen 7", 52000.0 + 4400.0 * gen),
        (cpu_family == "Ryzen 9", 74000.0 + 7200.0 * gen),
    ]
    for mask, vals in masks_and_formulas:
        base = np.where(mask, vals, base)
    return base


def infer_ssd_gen(df: pd.DataFrame) -> pd.Series:
    gen = df["cpu_generation"]
    is_hdd = df["storage_type"] == "HDD"
    ssd_gen = np.where(
        is_hdd,
        "None",
        np.where(
            gen <= 7,
            "SATA SSD",
            np.where(gen <= 11, "NVMe Gen 3", "NVMe Gen 4"),
        ),
    )
    return pd.Series(ssd_gen, index=df.index)


def apply_indian_component_pricing(df: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """Compute realistic Indian component-summed new price and generation-aware resale price."""
    rng = np.random.default_rng(seed)
    cal = df.copy()
    if "ssd_gen" not in cal.columns:
        cal["ssd_gen"] = infer_ssd_gen(cal)

    cpu_base = compute_cpu_base_price(cal["cpu_family"], cal["cpu_generation"])
    component_msrp = (
        cpu_base
        + cal["gpu_raw"].map(GPU_MSRP_ADDON).fillna(0).to_numpy()
        + cal["ram_gb"].map(RAM_MSRP_ADDON).fillna(0).to_numpy()
        + cal["ssd_gb"].map(SSD_MSRP_ADDON).fillna(0).to_numpy()
        + cal["ssd_gen"].map(SSD_GEN_ADDON).fillna(0).to_numpy()
        + cal["hdd_gb"].map(HDD_MSRP_ADDON).fillna(0).to_numpy()
        + cal["model"].map(MODEL_PREMIUM).fillna(0).to_numpy()
        + np.where(cal["screen_inches"] >= 17.0, 5000.0, 0.0)
    )
    noise_new = rng.uniform(0.96, 1.04, size=len(cal))
    cal["price_new_inr"] = np.round(np.maximum(28000.0, component_msrp * noise_new), -2)

    cond_mult = cal["condition"].map(
        {"Like New": 1.08, "Good": 0.98, "Fair": 0.87, "Poor": 0.72}
    ).to_numpy()
    batt_mult = 0.86 + 0.14 * (cal["battery_health_pct"].to_numpy() / 100.0)
    extra_mult = (
        np.where(cal["has_charger"], 1.02, 0.93)
        * np.where(cal["has_bill"], 1.06, 0.97)
        * (1.0 + 0.003 * cal["warranty_months_left"].to_numpy())
    )
    age_ret = np.maximum(0.16, 0.80 * (0.865 ** cal["age_years"].to_numpy()))

    is_amd = cal["cpu_vendor"].to_numpy() == "AMD"
    gen = cal["cpu_generation"].to_numpy().astype(float)
    gen_tech_mult = np.where(
        is_amd,
        0.68 + 0.36 * (gen / 8.0),
        0.62 + 0.42 * (gen / 14.0),
    )
    ssd_gen_mult = cal["ssd_gen"].map(SSD_GEN_TECH_MULT).fillna(1.0).to_numpy()

    noise_used = rng.uniform(0.97, 1.03, size=len(cal))
    used_inr = (
        cal["price_new_inr"].to_numpy()
        * age_ret
        * gen_tech_mult
        * ssd_gen_mult
        * cond_mult
        * batt_mult
        * extra_mult
        * noise_used
    )
    used_inr = np.clip(used_inr, 6500.0, cal["price_new_inr"].to_numpy() * 0.88)
    cal["used_price_inr"] = np.round(used_inr, -2)
    return cal


def generate_modern_component_rows(base_df: pd.DataFrame, n_rows: int = 750, seed: int = 19) -> pd.DataFrame:
    """Cover modern Gaming GPUs, Ryzen 9, up to 128GB RAM, 4TB SSD, NVMe Gen 3/4/5, and age 0-3."""
    rng = np.random.default_rng(seed)
    non_apple = base_df[base_df["brand"] != "Apple"]
    sampled = non_apple.sample(n=n_rows, replace=True, random_state=seed).reset_index(drop=True)

    sampled["age_years"] = rng.choice([0, 1, 2, 3], size=n_rows, p=[0.25, 0.35, 0.25, 0.15])
    is_amd = sampled["cpu_vendor"] == "AMD"
    sampled["cpu_generation"] = np.where(
        is_amd,
        rng.choice([5, 6, 7, 8], size=n_rows),
        rng.choice([11, 12, 13, 14], size=n_rows),
    )

    # Upgrade some AMD Ryzen 7 Gaming/high-end rows to Ryzen 9
    ryzen9_mask = (sampled["cpu_family"] == "Ryzen 7") & (rng.random(n_rows) < 0.35)
    sampled.loc[ryzen9_mask, "cpu_family"] = "Ryzen 9"

    gaming_mask = sampled["laptop_type"] == "Gaming"
    modern_gpus = [
        "Nvidia GeForce RTX 3050",
        "Nvidia GeForce RTX 3060",
        "Nvidia GeForce RTX 4050",
        "Nvidia GeForce RTX 4060",
    ]
    sampled.loc[gaming_mask, "gpu_raw"] = rng.choice(modern_gpus, size=int(gaming_mask.sum()))
    sampled.loc[gaming_mask, "gpu_brand"] = "Nvidia"
    sampled.loc[gaming_mask, "has_dedicated_gpu"] = True

    ssd_mask = sampled["storage_type"].isin(["SSD", "SSD+HDD"])
    sampled.loc[ssd_mask, "ssd_gb"] = rng.choice(
        [256, 512, 1024, 2048, 4096],
        size=int(ssd_mask.sum()),
        p=[0.12, 0.30, 0.28, 0.20, 0.10],
    )
    sampled["ssd_gen"] = "None"
    sampled.loc[ssd_mask, "ssd_gen"] = rng.choice(
        ["SATA SSD", "NVMe Gen 3", "NVMe Gen 4", "NVMe Gen 5"],
        size=int(ssd_mask.sum()),
        p=[0.10, 0.30, 0.45, 0.15],
    )

    hdd_mask = sampled["storage_type"].isin(["HDD", "SSD+HDD"])
    sampled.loc[hdd_mask, "hdd_gb"] = rng.choice(
        [500, 1000, 2000], size=int(hdd_mask.sum()), p=[0.25, 0.45, 0.30]
    )

    sampled["ram_gb"] = rng.choice(
        [8, 12, 16, 24, 32, 64, 128],
        size=n_rows,
        p=[0.18, 0.08, 0.32, 0.10, 0.18, 0.10, 0.04],
    )
    sampled["condition"] = np.where(
        sampled["age_years"] == 0,
        rng.choice(["Like New", "Good"], size=n_rows, p=[0.75, 0.25]),
        rng.choice(["Like New", "Good", "Fair"], size=n_rows, p=[0.40, 0.48, 0.12]),
    )
    sampled["battery_health_pct"] = np.where(
        sampled["age_years"] == 0,
        rng.integers(94, 101, size=n_rows),
        rng.integers(82, 97, size=n_rows),
    )
    sampled["warranty_months_left"] = np.where(
        sampled["age_years"] == 0,
        rng.integers(2, 12, size=n_rows),
        rng.choice([0, 3, 6], size=n_rows, p=[0.6, 0.25, 0.15]),
    )
    return apply_indian_component_pricing(sampled, seed=seed + 1)


def generate_apple_silicon_rows(n_rows: int = 420, seed: int = 42) -> pd.DataFrame:
    """Generate realistic Apple Silicon (M1-M4) MacBook rows calibrated to Indian resale pricing."""
    rng = np.random.default_rng(seed)
    chips = list(APPLE_SILICON_SPECS.keys())
    condition_mult = {"Like New": 1.05, "Good": 0.96, "Fair": 0.85, "Poor": 0.72}
    rows = []

    for _ in range(n_rows):
        chip = str(rng.choice(chips, p=[0.32, 0.28, 0.23, 0.17]))
        spec = APPLE_SILICON_SPECS[chip]
        model_name = str(rng.choice(list(spec["models"].keys())))
        model_meta = spec["models"][model_name]

        ram_gb = int(rng.choice(model_meta["rams"]))
        if ram_gb == 18:
            ram_gb = 24
        ssd_gb = int(rng.choice(model_meta["ssds"]))
        age_years = int(rng.choice(spec["age_choices"]))

        base_ram = model_meta["rams"][0]
        base_ssd = model_meta["ssds"][0]
        ram_addon = max(0, RAM_MSRP_ADDON.get(ram_gb, 0) - RAM_MSRP_ADDON.get(base_ram, 0))
        ssd_addon = max(0, SSD_MSRP_ADDON.get(ssd_gb, 0) - SSD_MSRP_ADDON.get(base_ssd, 0))
        price_new_inr = float(
            round((model_meta["base_new"] + ram_addon + ssd_addon) * rng.uniform(0.98, 1.02), -2)
        )

        if age_years == 0:
            condition = str(rng.choice(["Like New", "Good"], p=[0.75, 0.25]))
            battery_health_pct = int(rng.integers(94, 101))
        elif age_years <= 2:
            condition = str(rng.choice(["Like New", "Good", "Fair"], p=[0.40, 0.48, 0.12]))
            battery_health_pct = int(np.clip(rng.normal(91 - 3 * age_years, 4), 76, 99))
        else:
            condition = str(rng.choice(["Like New", "Good", "Fair", "Poor"], p=[0.18, 0.50, 0.25, 0.07]))
            battery_health_pct = int(np.clip(rng.normal(92 - 4 * age_years, 5), 62, 95))

        has_charger = bool(rng.random() < 0.94)
        has_bill = bool(rng.random() < (0.65 if age_years <= 2 else 0.40))
        warranty_months_left = int(rng.integers(1, 12)) if age_years == 0 else (
            int(rng.integers(0, 8)) if age_years == 1 and rng.random() < 0.35 else 0
        )

        age_factor = 0.78 * (0.83 ** age_years)
        battery_factor = 0.86 + 0.14 * (battery_health_pct / 100.0)
        extras_factor = (
            (1.02 if has_charger else 0.93)
            * (1.05 if has_bill else 0.97)
            * (1.0 + 0.003 * warranty_months_left)
        )
        noise = rng.uniform(0.96, 1.04)

        total_ratio = min(
            0.88,
            age_factor
            * spec["tech_mult"]
            * condition_mult[condition]
            * battery_factor
            * extras_factor
            * noise,
        )
        used_price_inr = float(round(max(22000.0, price_new_inr * total_ratio), -2))

        rows.append(
            {
                "brand": "Apple",
                "model": model_name,
                "laptop_type": "Notebook",
                "cpu_vendor": "Apple",
                "cpu_family": chip,
                "cpu_generation": spec["cpu_generation"],
                "ram_gb": ram_gb,
                "storage_type": "SSD",
                "ssd_gb": ssd_gb,
                "ssd_gen": spec["ssd_gen"],
                "hdd_gb": 0,
                "gpu_brand": "Apple",
                "has_dedicated_gpu": False,
                "gpu_raw": "Apple Integrated GPU",
                "screen_inches": model_meta["screen"],
                "os": "macOS",
                "price_new_inr": price_new_inr,
                "age_years": age_years,
                "condition": condition,
                "battery_health_pct": battery_health_pct,
                "has_charger": has_charger,
                "has_bill": has_bill,
                "warranty_months_left": warranty_months_left,
                "used_price_inr": used_price_inr,
            }
        )

    return pd.DataFrame(rows)


def build_training_dataframe() -> pd.DataFrame:
    raw_df = pd.read_csv(DATASET_PATH)

    invalid_apple = (raw_df["brand"] == "Apple") & (
        ~raw_df["cpu_family"].isin(["Core i5", "Core i7", "Core i9"])
    )
    cleaned_df = raw_df.loc[~invalid_apple].copy()

    intel_apple_mask = (cleaned_df["brand"] == "Apple") & (
        cleaned_df["cpu_family"].isin(["Core i5", "Core i7", "Core i9"])
    )
    cleaned_df.loc[intel_apple_mask, "cpu_generation"] = cleaned_df.loc[
        intel_apple_mask, "cpu_generation"
    ].clip(upper=10)

    calibrated_main = apply_indian_component_pricing(cleaned_df, seed=42)
    modern_rows = generate_modern_component_rows(cleaned_df, n_rows=750, seed=19)
    apple_silicon_df = generate_apple_silicon_rows(n_rows=420, seed=42)

    return pd.concat([calibrated_main, modern_rows, apple_silicon_df], ignore_index=True)


def prepare_features(df: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
    features = df[feature_cols].copy()
    for col in BOOL_FEATURES:
        if col in features.columns:
            features[col] = features[col].astype(int)
    for col in CAT_FEATURES:
        if col in features.columns:
            features[col] = features[col].astype(str)
    return features


def build_regressor() -> CatBoostRegressor:
    return CatBoostRegressor(
        iterations=450,
        learning_rate=0.07,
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
        model.fit(
            X.iloc[train_idx],
            y_log.iloc[train_idx],
            cat_features=CAT_FEATURES,
        )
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
    df = build_training_dataframe()
    y_log = np.log(df["used_price_inr"].astype(float))
    y_new_log = np.log(df["price_new_inr"].astype(float))

    X_base = prepare_features(df, BASE_FEATURES)
    X_with_price = prepare_features(df, WITH_PRICE_FEATURES)

    print(
        f"Training rows: {len(df)} (Apple Silicon: {(df['cpu_vendor'] == 'Apple').sum()})",
        flush=True,
    )
    print("Evaluating 3-fold CV without price_new_inr...", flush=True)
    metrics_without_price = evaluate_cv(X_base, y_log)
    print(f"  Without price_new_inr -> {metrics_without_price}", flush=True)

    print("Evaluating 3-fold CV with price_new_inr...", flush=True)
    metrics_with_price = evaluate_cv(X_with_price, y_log)
    print(f"  With price_new_inr    -> {metrics_with_price}", flush=True)

    print("Training final models on full dataset...", flush=True)
    without_price_model = build_regressor()
    without_price_model.fit(X_base, y_log, cat_features=CAT_FEATURES)

    with_price_model = build_regressor()
    with_price_model.fit(X_with_price, y_log, cat_features=CAT_FEATURES)

    new_price_model = build_regressor()
    new_price_model.fit(X_base, y_new_log, cat_features=CAT_FEATURES)

    bundle = {
        "model_version": "laptop_indian_component_catboost_v5_full_options",
        "target": "log_used_price_inr",
        "base_features": BASE_FEATURES,
        "with_price_features": WITH_PRICE_FEATURES,
        "cat_features": CAT_FEATURES,
        "without_price_model": without_price_model,
        "with_price_model": with_price_model,
        "new_price_model": new_price_model,
        "without_price_interval_half_width": round(
            1.5 * metrics_without_price["log_residual_std"], 4
        ),
        "with_price_interval_half_width": round(
            1.5 * metrics_with_price["log_residual_std"], 4
        ),
        "metrics": {
            "without_price_new_inr": metrics_without_price,
            "with_price_new_inr": metrics_with_price,
        },
    }

    joblib.dump(bundle, OUTPUT_MODEL_PATH, compress=3)
    print(f"Saved model bundle to {OUTPUT_MODEL_PATH}", flush=True)


if __name__ == "__main__":
    main()
