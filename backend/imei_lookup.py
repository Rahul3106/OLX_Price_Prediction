"""IMEI validation, external IMEI API adapter, and TAC specification lookup."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

CURRENT_YEAR = 2026

PHONE_MODEL_CATALOG: dict[tuple[str, str], dict[str, Any]] = {
    ("Apple", "iPhone 11"): {"launch_year": 2022, "ram_gb": 4, "storage_gb": 64, "network": "4G", "display_hz": 60, "camera_mp": 48, "launch_price_inr": 49999},
    ("Apple", "iPhone 12"): {"launch_year": 2021, "ram_gb": 4, "storage_gb": 128, "network": "5G", "display_hz": 60, "camera_mp": 48, "launch_price_inr": 65999},
    ("Apple", "iPhone 13"): {"launch_year": 2022, "ram_gb": 4, "storage_gb": 128, "network": "5G", "display_hz": 60, "camera_mp": 48, "launch_price_inr": 69999},
    ("Apple", "iPhone 14"): {"launch_year": 2023, "ram_gb": 6, "storage_gb": 128, "network": "5G", "display_hz": 60, "camera_mp": 48, "launch_price_inr": 79999},
    ("Apple", "iPhone 15"): {"launch_year": 2024, "ram_gb": 6, "storage_gb": 128, "network": "5G", "display_hz": 60, "camera_mp": 48, "launch_price_inr": 89999},
    ("Samsung", "Galaxy S23"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 74999},
    ("Samsung", "Galaxy S22"): {"launch_year": 2022, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 62999},
    ("Samsung", "Galaxy S21 FE"): {"launch_year": 2022, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 64, "launch_price_inr": 54999},
    ("Samsung", "Galaxy A54"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 38999},
    ("Samsung", "Galaxy M35"): {"launch_year": 2024, "ram_gb": 6, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 22999},
    ("OnePlus", "12"): {"launch_year": 2024, "ram_gb": 12, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 64999},
    ("OnePlus", "11R"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 39999},
    ("OnePlus", "Nord 3"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 33999},
    ("OnePlus", "9 Pro"): {"launch_year": 2021, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 48, "launch_price_inr": 64999},
    ("Google", "Pixel 8"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 75999},
    ("Google", "Pixel 7"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 90, "camera_mp": 50, "launch_price_inr": 59999},
    ("Google", "Pixel 7a"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 90, "camera_mp": 64, "launch_price_inr": 43999},
    ("Xiaomi", "Xiaomi 13 Pro"): {"launch_year": 2023, "ram_gb": 12, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 79999},
    ("Xiaomi", "Redmi Note 13 Pro"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 200, "launch_price_inr": 29999},
    ("Xiaomi", "Redmi Note 12 Pro"): {"launch_year": 2023, "ram_gb": 6, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 25999},
    ("Xiaomi", "Poco F5"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 64, "launch_price_inr": 29999},
    ("Nothing", "Phone (2)"): {"launch_year": 2023, "ram_gb": 12, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 44999},
    ("Nothing", "Phone (2a)"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 25999},
    ("Nothing", "Phone (1)"): {"launch_year": 2022, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 32999},
    ("Realme", "11 Pro+"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 200, "launch_price_inr": 32999},
    ("Realme", "GT Neo 3"): {"launch_year": 2022, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 36999},
    ("Realme", "Narzo 70"): {"launch_year": 2024, "ram_gb": 6, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 19999},
    ("iQOO", "12"): {"launch_year": 2024, "ram_gb": 12, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 52999},
    ("iQOO", "Neo 9 Pro"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 37999},
    ("iQOO", "Z9"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 21999},
    ("Vivo", "X90"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 59999},
    ("Vivo", "V29"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 32999},
    ("Vivo", "T3"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 22999},
    ("Oppo", "Find X5"): {"launch_year": 2022, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 69999},
    ("Oppo", "Reno 10"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 64, "launch_price_inr": 32999},
    ("Oppo", "F25"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 128, "network": "5G", "display_hz": 120, "camera_mp": 64, "launch_price_inr": 23999},
    ("Motorola", "Edge 50 Pro"): {"launch_year": 2024, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 34999},
    ("Motorola", "Edge 40"): {"launch_year": 2023, "ram_gb": 8, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 29999},
    ("Motorola", "G84"): {"launch_year": 2023, "ram_gb": 12, "storage_gb": 256, "network": "5G", "display_hz": 120, "camera_mp": 50, "launch_price_inr": 19999},
}

SUPPORTED_BRANDS = sorted({brand for brand, _ in PHONE_MODEL_CATALOG})

# Additional real TAC prefixes (including models mapped cleanly to "Other" with accurate specs)
TAC_SPEC_OVERRIDES: dict[str, dict[str, Any]] = {
    "86557806": {
        "brand": "Xiaomi",
        "model": "Other",
        "raw_device": "Xiaomi Redmi 12C (22120RN86I)",
        "launch_year": 2023,
        "ram_gb": 4,
        "storage_gb": 64,
        "network": "4G",
        "display_hz": 60,
        "camera_mp": 50,
        "launch_price_inr": 8999,
    },
}

TAC_PREFIX_MAP: dict[str, tuple[str, str]] = {
    "35391510": ("Apple", "iPhone 11"),
    "35304811": ("Apple", "iPhone 12"),
    "35141222": ("Apple", "iPhone 13"),
    "35629034": ("Apple", "iPhone 14"),
    "35449855": ("Apple", "iPhone 15"),
    "35574811": ("Samsung", "Galaxy S23"),
    "35198222": ("Samsung", "Galaxy S22"),
    "35267133": ("Samsung", "Galaxy A54"),
    "86123405": ("OnePlus", "12"),
    "86452106": ("OnePlus", "Nord 3"),
    "35891244": ("Google", "Pixel 8"),
    "86904305": ("Xiaomi", "Redmi Note 13 Pro"),
    "35771209": ("Nothing", "Phone (2)"),
}


def is_valid_imei_luhn(imei: str) -> bool:
    if not isinstance(imei, str) or len(imei) != 15 or not imei.isdigit():
        return False
    total = 0
    for idx, ch in enumerate(imei):
        digit = int(ch)
        if idx % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def _match_catalog_device(raw_brand: str, raw_model: str) -> tuple[str, str] | None:
    brand_lower = raw_brand.strip().lower()
    model_lower = raw_model.strip().lower()
    for (cat_brand, cat_model) in PHONE_MODEL_CATALOG:
        if cat_brand.lower() == brand_lower and cat_model.lower() in model_lower:
            return cat_brand, cat_model
    for cat_brand in SUPPORTED_BRANDS:
        if cat_brand.lower() == brand_lower:
            return cat_brand, "Other"
    return None


def _query_external_imei_api(
    imei: str, provider: str, api_key: str
) -> tuple[tuple[str, str] | None, str | None]:
    if not api_key or provider == "tac_local":
        return None, None

    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
    if provider == "imeicheck":
        req = urllib.request.Request(
            "https://api.imeicheck.net/v1/checks",
            data=json.dumps({"serviceId": 1, "deviceId": imei}).encode("utf-8"),
            headers={**headers, "Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            method="POST",
        )
    elif provider == "imeidb":
        req = urllib.request.Request(
            f"https://imeidb.xyz/api/imei/{imei}?format=json",
            headers={**headers, "X-Api-Key": api_key},
            method="GET",
        )
    elif provider == "imei_info":
        req = urllib.request.Request(
            f"https://dash.imei.info/api/check/0/?imei={imei}&API_KEY={api_key}",
            headers=headers,
            method="GET",
        )
    else:
        return None, f"Unsupported IMEI_API_PROVIDER '{provider}'."

    try:
        with urllib.request.urlopen(req, timeout=7) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        try:
            detail = json.loads(body).get("detail") or json.loads(body).get("message")
        except Exception:
            detail = body[:140]
        return None, f"{provider} returned HTTP {exc.code}: {detail}"
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return None, f"{provider} request failed: {exc}"

    data = payload.get("data") or payload.get("device") or payload.get("result") or payload
    if not isinstance(data, dict):
        return None, None

    brand = str(data.get("brand") or data.get("manufacturer") or "").strip()
    model = str(data.get("model") or data.get("modelName") or data.get("name") or "").strip()
    if not brand or not model:
        return None, None
    return (brand, model), None


def lookup_phone_by_imei(imei: str) -> dict[str, Any]:
    cleaned = "".join(ch for ch in str(imei) if ch.isdigit())
    if not is_valid_imei_luhn(cleaned):
        raise ValueError("Enter a valid 15-digit IMEI number (must pass Luhn check).")

    provider = os.getenv("IMEI_API_PROVIDER", "imei_info").strip().lower()
    api_key = os.getenv("IMEI_API_KEY", "").strip()

    matched_pair = None
    raw_label = None
    source = "tac_catalog"

    api_result, api_notice = _query_external_imei_api(cleaned, provider, api_key)
    if api_result is not None:
        raw_brand, raw_model = api_result
        raw_label = f"{raw_brand} {raw_model}".strip()
        matched_pair = _match_catalog_device(raw_brand, raw_model)
        source = f"api:{provider}"

    tac = cleaned[:8]
    if matched_pair is None and tac in TAC_SPEC_OVERRIDES:
        override = TAC_SPEC_OVERRIDES[tac]
        age_years = max(0, min(8, CURRENT_YEAR - override["launch_year"]))
        return {
            "found": True,
            "imei": cleaned,
            "tac": tac,
            "source": "tac_catalog",
            "raw_device": override["raw_device"],
            "api_notice": api_notice,
            "specs": {
                "brand": override["brand"],
                "model": override["model"],
                "ram_gb": override["ram_gb"],
                "storage_gb": override["storage_gb"],
                "network": override["network"],
                "display_hz": override["display_hz"],
                "camera_mp": override["camera_mp"],
                "launch_year": override["launch_year"],
                "age_years": age_years,
                "launch_price_inr": override["launch_price_inr"],
            },
        }

    if matched_pair is None:
        matched_pair = TAC_PREFIX_MAP.get(tac)
        if matched_pair is not None:
            source = "tac_catalog"

    if matched_pair is None:
        return {
            "found": False,
            "imei": cleaned,
            "tac": tac,
            "source": source,
            "raw_device": raw_label,
            "api_notice": api_notice,
            "message": api_notice
            or (
                "IMEI checksum is valid, but this TAC was not matched automatically. "
                "Please select your phone model manually."
            ),
        }

    brand, model = matched_pair
    if (brand, model) in PHONE_MODEL_CATALOG:
        specs = PHONE_MODEL_CATALOG[(brand, model)]
    else:
        specs = {
            "launch_year": 2023,
            "ram_gb": 8,
            "storage_gb": 128,
            "network": "5G",
            "display_hz": 120,
            "camera_mp": 50,
            "launch_price_inr": 24999,
        }
    age_years = max(0, min(8, CURRENT_YEAR - specs["launch_year"]))
    return {
        "found": True,
        "imei": cleaned,
        "tac": tac,
        "source": source,
        "raw_device": raw_label or f"{brand} {model}",
        "api_notice": api_notice,
        "specs": {
            "brand": brand,
            "model": model,
            "ram_gb": specs["ram_gb"],
            "storage_gb": specs["storage_gb"],
            "network": specs["network"],
            "display_hz": specs["display_hz"],
            "camera_mp": specs["camera_mp"],
            "launch_year": specs["launch_year"],
            "age_years": age_years,
            "launch_price_inr": specs["launch_price_inr"],
        },
    }
