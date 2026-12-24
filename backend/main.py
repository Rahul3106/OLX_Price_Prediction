import os

import joblib
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

try:
    from backend.imei_lookup import lookup_phone_by_imei
except ImportError:
    from imei_lookup import lookup_phone_by_imei

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))

PHONE_BRAND_MODELS = {
    "Apple": {"iPhone 11", "iPhone 12", "iPhone 13", "iPhone 14", "iPhone 15", "Other"},
    "Google": {"Pixel 7", "Pixel 7a", "Pixel 8", "Other"},
    "Motorola": {"Edge 40", "Edge 50 Pro", "G84", "Other"},
    "Nothing": {"Phone (1)", "Phone (2)", "Phone (2a)", "Other"},
    "OnePlus": {"11R", "12", "9 Pro", "Nord 3", "Other"},
    "Oppo": {"F25", "Find X5", "Reno 10", "Other"},
    "Realme": {"11 Pro+", "GT Neo 3", "Narzo 70", "Other"},
    "Samsung": {"Galaxy A54", "Galaxy M35", "Galaxy S21 FE", "Galaxy S22", "Galaxy S23", "Other"},
    "Vivo": {"T3", "V29", "X90", "Other"},
    "Xiaomi": {"Poco F5", "Redmi Note 12 Pro", "Redmi Note 13 Pro", "Xiaomi 13 Pro", "Other"},
    "iQOO": {"12", "Neo 9 Pro", "Z9", "Other"},
}
PHONE_BRANDS = set(PHONE_BRAND_MODELS.keys())
PHONE_RAM_OPTIONS = {4, 6, 8, 12, 16}
PHONE_STORAGE_OPTIONS = {64, 128, 256, 512}
PHONE_DISPLAY_HZ_OPTIONS = {60, 90, 120}
PHONE_CAMERA_MP_OPTIONS = {48, 50, 64, 108, 200}
PHONE_NETWORK_OPTIONS = {"4G", "5G"}
PHONE_CONDITIONS = {"Excellent", "Good", "Fair", "Poor"}
PHONE_REPAIR_HISTORY_OPTIONS = {"None", "Battery Replaced", "Screen Replaced", "Motherboard Repair"}
PHONE_YES_NO = {"Yes", "No"}

LAPTOP_BRAND_MODELS = {
    "HP": {
        "Notebook": {"250 G7", "EliteBook 840", "Envy 13", "Pavilion 15", "ProBook 450", "Other"},
        "Gaming": {"Pavilion 15", "Other"},
    },
    "Dell": {
        "Notebook": {"Inspiron 15", "Inspiron 3567", "Latitude 5490", "Vostro 3580", "XPS 13", "Other"},
        "Gaming": {"Inspiron 15", "Other"},
    },
    "Lenovo": {
        "Notebook": {"IdeaPad 330", "ThinkPad E14", "ThinkPad T480", "V15", "Other"},
        "Gaming": {"Legion Y540", "Other"},
    },
    "Asus": {
        "Notebook": {"VivoBook 15", "X541UA", "ZenBook 14", "Other"},
        "Gaming": {"TUF Gaming", "Other"},
    },
    "Acer": {
        "Notebook": {"Aspire 5", "Extensa 15", "Swift 3", "Other"},
        "Gaming": {"Nitro 5", "Other"},
    },
    "MSI": {
        "Notebook": {"Modern 14", "Other"},
        "Gaming": {"GF63", "GL63", "Other"},
    },
    "Apple": {
        "Notebook": {
            "MacBook Air",
            "MacBook Pro 13",
            "MacBook Pro 14",
            "MacBook Pro 15",
            "MacBook Pro 16",
            "Other",
        },
    },
    "Samsung": {
        "Notebook": {"Galaxy Book", "Notebook 9", "Other"},
    },
    "Toshiba": {
        "Notebook": {"Portege Z30", "Satellite C50", "Other"},
    },
}
LAPTOP_BRANDS = set(LAPTOP_BRAND_MODELS.keys())
LAPTOP_CPU_VENDORS = {
    "Apple M1": "Apple",
    "Apple M2": "Apple",
    "Apple M3": "Apple",
    "Apple M4": "Apple",
    "Core i3": "Intel",
    "Core i5": "Intel",
    "Core i7": "Intel",
    "Core i9": "Intel",
    "Ryzen 3": "AMD",
    "Ryzen 5": "AMD",
    "Ryzen 7": "AMD",
    "Ryzen 9": "AMD",
}
APPLE_SILICON_GENERATIONS = {
    "Apple M1": 11,
    "Apple M2": 12,
    "Apple M3": 13,
    "Apple M4": 14,
}
APPLE_CPU_FAMILIES = {"Apple M1", "Apple M2", "Apple M3", "Apple M4", "Core i5", "Core i7", "Core i9"}
NON_APPLE_CPU_FAMILIES = {"Core i3", "Core i5", "Core i7", "Core i9", "Ryzen 3", "Ryzen 5", "Ryzen 7", "Ryzen 9"}
LAPTOP_GPU_META = {
    "Apple Integrated GPU": ("Apple", 0),
    "Intel Iris Plus Graphics 640": ("Intel", 0),
    "Intel UHD Graphics 620": ("Intel", 0),
    "Intel HD Graphics 620": ("Intel", 0),
    "AMD Radeon Graphics": ("AMD", 0),
    "Nvidia GeForce RTX 3050": ("Nvidia", 1),
    "Nvidia GeForce RTX 3060": ("Nvidia", 1),
    "Nvidia GeForce RTX 4050": ("Nvidia", 1),
    "Nvidia GeForce RTX 4060": ("Nvidia", 1),
    "Nvidia GeForce GTX 1650": ("Nvidia", 1),
    "Nvidia GeForce GTX 1050": ("Nvidia", 1),
    "Nvidia GeForce MX150": ("Nvidia", 1),
    "AMD Radeon RX 560": ("AMD", 1),
}
INTEL_INTEGRATED_GPUS = {
    "Intel Iris Plus Graphics 640",
    "Intel UHD Graphics 620",
    "Intel HD Graphics 620",
}
GAMING_DEDICATED_GPUS = {
    "Nvidia GeForce RTX 3050",
    "Nvidia GeForce RTX 3060",
    "Nvidia GeForce RTX 4050",
    "Nvidia GeForce RTX 4060",
    "Nvidia GeForce GTX 1650",
    "Nvidia GeForce GTX 1050",
    "Nvidia GeForce MX150",
    "AMD Radeon RX 560",
}
LAPTOP_CONDITIONS = {"Like New", "Good", "Fair", "Poor"}
APPLE_SILICON_RAM_OPTIONS = {8, 16, 24, 32, 36, 48, 64, 96, 128}
APPLE_INTEL_RAM_OPTIONS = {8, 16, 32, 64}
STANDARD_RAM_OPTIONS = {4, 8, 12, 16, 24, 32, 64, 128}
APPLE_SILICON_SSD_OPTIONS = {256, 512, 1024, 2048, 4096}
STANDARD_SSD_OPTIONS = {128, 256, 512, 1024, 2048, 4096}
STANDARD_HDD_OPTIONS = {500, 1000, 2000}
APPLE_SILICON_SSD_GEN_OPTIONS = {"NVMe Gen 3", "NVMe Gen 4"}
APPLE_INTEL_SSD_GEN_OPTIONS = {"SATA SSD", "NVMe Gen 3"}
STANDARD_SSD_GEN_OPTIONS = {"SATA SSD", "NVMe Gen 3", "NVMe Gen 4", "NVMe Gen 5"}
APPLE_SILICON_SCREEN_OPTIONS = {13.3, 13.6, 14.2, 16.2}
APPLE_INTEL_SCREEN_OPTIONS = {13.3, 15.6}
STANDARD_SCREEN_OPTIONS = {11.6, 13.3, 14.0, 15.6, 17.3}


def _load_model(file_name):
    model_path = os.path.join(MODEL_DIR, file_name)
    if not os.path.exists(model_path):
        return None

    try:
        return joblib.load(model_path)
    except Exception as exc:  # pragma: no cover - defensive for deployment
        app.logger.warning("Could not load %s: %s", file_name, exc)
        return None


app = Flask(__name__)
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]
CORS(
    app,
    resources={r"/api/*": {"origins": allowed_origins}},
    supports_credentials=True,
)

phone_model = _load_model("phone_price_prediction_model_second.pkl")
laptop_model = _load_model("laptop_price_prediction_model.pkl")

if phone_model is not None:
    app.logger.info("Phone model loaded successfully.")
else:
    app.logger.warning("Phone model file is missing or unreadable.")

if laptop_model is not None:
    app.logger.info("Laptop model loaded successfully.")
else:
    app.logger.warning("Laptop model file is missing or unreadable.")


def _error(message, status_code):
    return jsonify({"success": False, "error": message}), status_code


def _get_json_object():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, _error("A JSON object is required.", 400)
    return data, None


def _required_fields(data, fields):
    missing = [field for field in fields if field not in data]
    if missing:
        return _error(f"Missing field: {missing[0]}", 400)
    return None


def _choice(data, field, choices, label):
    value = data[field]
    if not isinstance(value, str) or value.strip() not in choices:
        raise ValueError(f"Select a valid {label}.")
    return value.strip()


def _number(data, field, label, minimum, maximum, integer=False):
    value = data[field]
    if isinstance(value, bool):
        raise ValueError(f"{label} must be a number.")

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a number.") from None

    if not np.isfinite(number):
        raise ValueError(f"{label} must be finite.")
    if integer and not number.is_integer():
        raise ValueError(f"{label} must be a whole number.")
    if number < minimum or number > maximum:
        raise ValueError(f"{label} must be between {minimum} and {maximum}.")
    return int(number) if integer else number


def _boolean(data, field, label):
    value = data[field]
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int) and value in (0, 1):
        return value
    raise ValueError(f"{label} must be true or false.")


def _model_failure(category):
    app.logger.exception("%s prediction failed", category)
    return _error("The prediction model could not process this request.", 500)


@app.route("/", methods=["GET"])
def home():
    return jsonify(
        {
            "success": True,
            "message": "OLX Price Prediction API is running",
            "available_routes": [
                "/api/phone/predict",
                "/api/phone/imei-lookup",
                "/api/predict/laptop",
            ],
        }
    )


@app.route("/api/phone/imei-lookup", methods=["POST"])
def imei_lookup():
    data, error_response = _get_json_object()
    if error_response:
        return error_response

    error_response = _required_fields(data, ["imei"])
    if error_response:
        return error_response

    try:
        result = lookup_phone_by_imei(str(data["imei"]))
    except ValueError as error:
        return _error(str(error), 400)

    return jsonify({"success": True, **result})


@app.route("/api/phone/predict", methods=["POST"])
def predict_phone():
    data, error_response = _get_json_object()
    if error_response:
        return error_response

    required_fields = [
        "brand",
        "model",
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
    error_response = _required_fields(data, required_fields)
    if error_response:
        return error_response

    try:
        brand = _choice(data, "brand", PHONE_BRANDS, "brand")
        model = _choice(data, "model", PHONE_BRAND_MODELS[brand], "model")
        age_years = _number(data, "age_years", "Phone age", 0, 8, integer=True)
        launch_year = (
            _number(data, "launch_year", "Launch year", 2018, 2026, integer=True)
            if data.get("launch_year") not in (None, "")
            else 2026 - age_years
        )
        ram_gb = _number(data, "ram_gb", "RAM", 4, 16, integer=True)
        if ram_gb not in PHONE_RAM_OPTIONS:
            raise ValueError("Select a valid market RAM size.")

        storage_gb = _number(data, "storage_gb", "Storage", 64, 512, integer=True)
        if storage_gb not in PHONE_STORAGE_OPTIONS:
            raise ValueError("Select a valid market storage size.")

        display_hz = _number(data, "display_hz", "Display refresh rate", 60, 120, integer=True)
        if display_hz not in PHONE_DISPLAY_HZ_OPTIONS:
            raise ValueError("Select a valid display refresh rate.")

        battery_health_pct = _number(
            data, "battery_health_pct", "Battery health", 40, 100, integer=True
        )
        camera_mp = _number(data, "camera_mp", "Main camera", 48, 200, integer=True)
        if camera_mp not in PHONE_CAMERA_MP_OPTIONS:
            raise ValueError("Select a valid main camera resolution.")

        condition = _choice(data, "condition", PHONE_CONDITIONS, "condition")
        screen_crack = _choice(data, "screen_crack", PHONE_YES_NO, "screen crack status")
        box = _choice(data, "box", PHONE_YES_NO, "box status")
        charger = _choice(data, "charger", PHONE_YES_NO, "charger status")
        invoice = _choice(data, "invoice", PHONE_YES_NO, "invoice status")
        warranty = _choice(data, "warranty", PHONE_YES_NO, "warranty status")
        network = _choice(data, "network", PHONE_NETWORK_OPTIONS, "network type")
        repair_history = _choice(
            data, "repair_history", PHONE_REPAIR_HISTORY_OPTIONS, "repair history"
        )

        raw_launch_price = data.get("launch_price_inr")
        launch_price_inr = (
            _number(data, "launch_price_inr", "Launch price", 5000, 250000)
            if raw_launch_price is not None and str(raw_launch_price).strip() != ""
            else None
        )
    except ValueError as error:
        return _error(str(error), 400)

    input_data = pd.DataFrame(
        {
            "brand": [brand],
            "model": [model],
            "launch_year": [launch_year],
            "age_years": [age_years],
            "ram_gb": [ram_gb],
            "storage_gb": [storage_gb],
            "display_hz": [display_hz],
            "battery_health_pct": [battery_health_pct],
            "camera_mp": [camera_mp],
            "condition": [condition],
            "screen_crack": [screen_crack],
            "box": [box],
            "charger": [charger],
            "invoice": [invoice],
            "warranty": [warranty],
            "network": [network],
            "repair_history": [repair_history],
        }
    )

    if phone_model is None:
        return _model_failure("Phone")

    estimated_launch_price = None
    try:
        if isinstance(phone_model, dict):
            if launch_price_inr is not None:
                estimator = phone_model["with_price_model"]
                half_width = float(phone_model.get("with_price_interval_half_width", 0.10))
                effective_launch = max(float(launch_price_inr), 19999.0)
                model_input = input_data.assign(launch_price_inr=effective_launch)
                estimated_launch_price = float(launch_price_inr)
                scale_factor = float(launch_price_inr) / effective_launch
            else:
                estimator = phone_model["without_price_model"]
                half_width = float(phone_model.get("without_price_interval_half_width", 0.13))
                model_input = input_data
                scale_factor = 1.0
                launch_model = phone_model.get("launch_price_model")
                if launch_model is not None:
                    estimated_launch_price = float(
                        np.exp(float(launch_model.predict(input_data)[0]))
                    )
        else:
            estimator = phone_model
            half_width = 0.13
            scale_factor = 1.0
            model_input = (
                input_data.assign(launch_price_inr=launch_price_inr)
                if launch_price_inr is not None
                else input_data
            )
            if launch_price_inr is not None:
                estimated_launch_price = float(launch_price_inr)

        prediction = float(estimator.predict(model_input)[0])
        price = float(np.exp(prediction)) * scale_factor
        lower_bound = float(np.exp(prediction - half_width)) * scale_factor
        upper_bound = float(np.exp(prediction + half_width)) * scale_factor
        if not np.all(np.isfinite([price, lower_bound, upper_bound])):
            raise ValueError("The model returned an invalid price.")
    except Exception:
        return _model_failure("Phone")

    response_payload = {
        "success": True,
        "predicted_price": round(price, 2),
        "lower_bound": round(lower_bound, 2),
        "upper_bound": round(upper_bound, 2),
    }
    if estimated_launch_price is not None and np.isfinite(estimated_launch_price):
        response_payload["estimated_launch_price"] = round(estimated_launch_price, 2)

    return jsonify(response_payload)


@app.route("/api/predict/laptop", methods=["POST"])
def predict_laptop():
    data, error_response = _get_json_object()
    if error_response:
        return error_response

    required_fields = [
        "brand",
        "model",
        "laptop_type",
        "cpu_family",
        "ram_gb",
        "storage_type",
        "ssd_gb",
        "hdd_gb",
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
    error_response = _required_fields(data, required_fields)
    if error_response:
        return error_response

    try:
        brand = _choice(data, "brand", LAPTOP_BRANDS, "brand")
        allowed_types = set(LAPTOP_BRAND_MODELS[brand].keys())
        laptop_type = _choice(data, "laptop_type", allowed_types, "laptop type")
        model = _choice(
            data, "model", LAPTOP_BRAND_MODELS[brand][laptop_type], "model"
        )

        allowed_cpus = (
            APPLE_CPU_FAMILIES if brand == "Apple" else NON_APPLE_CPU_FAMILIES
        )
        cpu_family = _choice(data, "cpu_family", allowed_cpus, "CPU family")

        if cpu_family in APPLE_SILICON_GENERATIONS:
            cpu_generation = APPLE_SILICON_GENERATIONS[cpu_family]
        else:
            if "cpu_generation" not in data:
                raise ValueError("Missing field: cpu_generation")
            if brand == "Apple":
                gen_min, gen_max = 4, 10
            elif cpu_family.startswith("Ryzen"):
                gen_min, gen_max = 1, 8
            else:
                gen_min, gen_max = 4, 14
            cpu_generation = _number(
                data, "cpu_generation", "CPU generation", gen_min, gen_max, integer=True
            )

        ram_gb = _number(data, "ram_gb", "RAM", 4, 128, integer=True)
        if cpu_family in APPLE_SILICON_GENERATIONS:
            allowed_ram = APPLE_SILICON_RAM_OPTIONS
        elif brand == "Apple":
            allowed_ram = APPLE_INTEL_RAM_OPTIONS
        else:
            allowed_ram = STANDARD_RAM_OPTIONS
        if ram_gb not in allowed_ram:
            raise ValueError("Select a valid market RAM size.")

        allowed_storage = {"SSD"} if brand == "Apple" else {"SSD", "SSD+HDD", "HDD"}
        storage_type = _choice(data, "storage_type", allowed_storage, "storage type")
        ssd_gb = _number(data, "ssd_gb", "SSD storage", 0, 4096, integer=True)
        hdd_gb = _number(data, "hdd_gb", "HDD storage", 0, 2000, integer=True)
        allowed_ssd = (
            APPLE_SILICON_SSD_OPTIONS
            if cpu_family in APPLE_SILICON_GENERATIONS
            else STANDARD_SSD_OPTIONS
        )
        if storage_type == "SSD":
            if ssd_gb not in allowed_ssd or hdd_gb != 0:
                raise ValueError("Select a valid market SSD size with 0 GB HDD.")
        elif storage_type == "HDD":
            if hdd_gb not in STANDARD_HDD_OPTIONS or ssd_gb != 0:
                raise ValueError("Select a valid market HDD size with 0 GB SSD.")
        elif storage_type == "SSD+HDD":
            if ssd_gb not in allowed_ssd or hdd_gb not in STANDARD_HDD_OPTIONS:
                raise ValueError("Select valid market SSD and HDD sizes.")

        if storage_type == "HDD":
            raw_ssd_gen = data.get("ssd_gen", "None")
            if raw_ssd_gen not in ("None", "", None):
                raise ValueError("SSD generation must be None for HDD-only storage.")
            ssd_gen = "None"
        else:
            if "ssd_gen" not in data:
                raise ValueError("Missing field: ssd_gen")
            if cpu_family in APPLE_SILICON_GENERATIONS:
                allowed_ssd_gens = APPLE_SILICON_SSD_GEN_OPTIONS
            elif brand == "Apple":
                allowed_ssd_gens = APPLE_INTEL_SSD_GEN_OPTIONS
            else:
                allowed_ssd_gens = STANDARD_SSD_GEN_OPTIONS
            ssd_gen = _choice(data, "ssd_gen", allowed_ssd_gens, "SSD generation")

        if cpu_family in APPLE_SILICON_GENERATIONS:
            allowed_gpus = {"Apple Integrated GPU"}
        elif laptop_type == "Gaming":
            allowed_gpus = GAMING_DEDICATED_GPUS
        elif cpu_family.startswith("Ryzen"):
            allowed_gpus = {"AMD Radeon Graphics"}
        else:
            allowed_gpus = INTEL_INTEGRATED_GPUS

        gpu_raw = _choice(data, "gpu_raw", allowed_gpus, "GPU")
        screen_inches = _number(data, "screen_inches", "Screen size", 11.6, 17.3)
        if cpu_family in APPLE_SILICON_GENERATIONS:
            allowed_screens = APPLE_SILICON_SCREEN_OPTIONS
        elif brand == "Apple":
            allowed_screens = APPLE_INTEL_SCREEN_OPTIONS
        else:
            allowed_screens = STANDARD_SCREEN_OPTIONS
        if round(screen_inches, 1) not in allowed_screens:
            raise ValueError("Select a valid market screen size.")
        allowed_os = {"macOS"} if brand == "Apple" else {"Windows", "Linux"}
        os_name = _choice(data, "os", allowed_os, "operating system")
        age_years = _number(data, "age_years", "Laptop age", 0, 15, integer=True)
        condition = _choice(data, "condition", LAPTOP_CONDITIONS, "condition")
        battery_health_pct = _number(
            data, "battery_health_pct", "Battery health", 10, 100, integer=True
        )
        has_charger = _boolean(data, "has_charger", "Original charger")
        has_bill = _boolean(data, "has_bill", "Original bill")
        warranty_months_left = _number(
            data, "warranty_months_left", "Remaining warranty", 0, 36, integer=True
        )

        raw_price_new = data.get("price_new_inr")
        price_new_inr = (
            _number(
                data, "price_new_inr", "Original purchase price", 10000, 500000
            )
            if raw_price_new is not None and str(raw_price_new).strip() != ""
            else None
        )
    except ValueError as error:
        return _error(str(error), 400)

    cpu_vendor = LAPTOP_CPU_VENDORS[cpu_family]
    gpu_brand, has_dedicated_gpu = LAPTOP_GPU_META[gpu_raw]

    input_data = pd.DataFrame(
        {
            "brand": [brand],
            "model": [model],
            "laptop_type": [laptop_type],
            "cpu_vendor": [cpu_vendor],
            "cpu_family": [cpu_family],
            "cpu_generation": [cpu_generation],
            "ram_gb": [ram_gb],
            "storage_type": [storage_type],
            "ssd_gb": [ssd_gb],
            "ssd_gen": [ssd_gen],
            "hdd_gb": [hdd_gb],
            "gpu_brand": [gpu_brand],
            "has_dedicated_gpu": [has_dedicated_gpu],
            "gpu_raw": [gpu_raw],
            "screen_inches": [screen_inches],
            "os": [os_name],
            "age_years": [age_years],
            "condition": [condition],
            "battery_health_pct": [battery_health_pct],
            "has_charger": [has_charger],
            "has_bill": [has_bill],
            "warranty_months_left": [warranty_months_left],
        }
    )

    if laptop_model is None:
        return _model_failure("Laptop")

    estimated_new_price = None
    try:
        if isinstance(laptop_model, dict):
            if price_new_inr is not None:
                estimator = laptop_model["with_price_model"]
                half_width = float(
                    laptop_model.get("with_price_interval_half_width", 0.10)
                )
                model_input = input_data.assign(price_new_inr=price_new_inr)
                estimated_new_price = float(price_new_inr)
            else:
                estimator = laptop_model["without_price_model"]
                half_width = float(
                    laptop_model.get("without_price_interval_half_width", 0.13)
                )
                model_input = input_data
                new_model = laptop_model.get("new_price_model")
                if new_model is not None:
                    estimated_new_price = float(
                        np.exp(float(new_model.predict(input_data)[0]))
                    )
        else:
            estimator = laptop_model
            half_width = 0.13
            model_input = (
                input_data.assign(price_new_inr=price_new_inr)
                if price_new_inr is not None
                else input_data
            )
            if price_new_inr is not None:
                estimated_new_price = float(price_new_inr)

        prediction = float(estimator.predict(model_input)[0])
        predicted_price = float(np.exp(prediction))
        lower_bound = float(np.exp(prediction - half_width))
        upper_bound = float(np.exp(prediction + half_width))
        if not np.all(np.isfinite([predicted_price, lower_bound, upper_bound])):
            raise ValueError("The model returned an invalid price.")
    except Exception:
        return _model_failure("Laptop")

    response_payload = {
        "success": True,
        "predicted_price": round(predicted_price, 2),
        "lower_bound": round(lower_bound, 2),
        "upper_bound": round(upper_bound, 2),
    }
    if estimated_new_price is not None and np.isfinite(estimated_new_price):
        response_payload["estimated_new_price"] = round(estimated_new_price, 2)

    return jsonify(response_payload)


if __name__ == "__main__":
    app.run(
        debug=os.getenv("FLASK_DEBUG", "false").strip().lower() == "true",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "5000")),
    )
