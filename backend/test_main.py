import unittest
from unittest.mock import patch

import numpy as np

from backend import main


class FixedModel:
    def __init__(self, value=10.0, fail=False):
        self.value = value
        self.fail = fail
        self.input = None

    def predict(self, values):
        if self.fail:
            raise RuntimeError("model unavailable")
        self.input = values.copy()
        return np.array([self.value])


class PredictionApiTests(unittest.TestCase):
    def setUp(self):
        self.client = main.app.test_client()

    def test_phone_prediction_returns_point_and_range(self):
        model = FixedModel()
        payload = {
            "brand": "Apple",
            "model": "iPhone 13",
            "age_years": 3,
            "ram_gb": 4,
            "storage_gb": 128,
            "display_hz": 60,
            "battery_health_pct": 85,
            "camera_mp": 48,
            "condition": "Good",
            "screen_crack": "No",
            "box": "Yes",
            "charger": "Yes",
            "invoice": "Yes",
            "warranty": "No",
            "network": "5G",
            "repair_history": "None",
        }
        with patch.object(main, "phone_model", model):
            response = self.client.post("/api/phone/predict", json=payload)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.json),
            {"success", "predicted_price", "lower_bound", "upper_bound"},
        )
        self.assertLess(response.json["lower_bound"], response.json["predicted_price"])
        self.assertLess(response.json["predicted_price"], response.json["upper_bound"])
        self.assertEqual(model.input.loc[0, "launch_year"], 2023)

    def test_phone_rejects_invalid_ram_or_model(self):
        response = self.client.post(
            "/api/phone/predict",
            json={
                "brand": "Apple",
                "model": "Galaxy S23",
                "age_years": 2,
                "ram_gb": 8,
                "storage_gb": 128,
                "display_hz": 120,
                "battery_health_pct": 90,
                "camera_mp": 50,
                "condition": "Good",
                "screen_crack": "No",
                "box": "Yes",
                "charger": "Yes",
                "invoice": "Yes",
                "warranty": "No",
                "network": "5G",
                "repair_history": "None",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("model", response.json["error"].lower())

    def test_phone_imei_lookup_validates_luhn_and_resolves_tac(self):
        bad_resp = self.client.post(
            "/api/phone/imei-lookup", json={"imei": "123456789012345"}
        )
        self.assertEqual(bad_resp.status_code, 400)

        # Valid Luhn IMEI with Samsung Galaxy S23 TAC 35574811
        with patch.dict(main.os.environ, {"IMEI_API_PROVIDER": "tac_local"}):
            ok_resp = self.client.post(
                "/api/phone/imei-lookup", json={"imei": "355748110000002"}
            )
            redmi_resp = self.client.post(
                "/api/phone/imei-lookup", json={"imei": "865578063453392"}
            )
        self.assertEqual(ok_resp.status_code, 200)
        self.assertTrue(ok_resp.json["found"])
        self.assertEqual(ok_resp.json["specs"]["brand"], "Samsung")
        self.assertEqual(ok_resp.json["specs"]["model"], "Galaxy S23")
        self.assertEqual(redmi_resp.status_code, 200)
        self.assertTrue(redmi_resp.json["found"])
        self.assertEqual(redmi_resp.json["specs"]["brand"], "Xiaomi")
        self.assertEqual(redmi_resp.json["specs"]["model"], "Other")

    def test_laptop_prediction_uses_expected_features(self):
        model = FixedModel()
        payload = {
            "brand": "Dell",
            "model": "Inspiron 15",
            "laptop_type": "Notebook",
            "cpu_family": "Core i5",
            "cpu_generation": 11,
            "ram_gb": 8,
            "storage_type": "SSD",
            "ssd_gb": 512,
            "ssd_gen": "NVMe Gen 3",
            "hdd_gb": 0,
            "gpu_raw": "Intel Iris Plus Graphics 640",
            "screen_inches": 15.6,
            "os": "Windows",
            "age_years": 3,
            "condition": "Good",
            "battery_health_pct": 85,
            "has_charger": True,
            "has_bill": True,
            "warranty_months_left": 6,
        }
        with patch.object(main, "laptop_model", model):
            response = self.client.post("/api/predict/laptop", json=payload)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(model.input.columns),
            [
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
            ],
        )
        self.assertEqual(model.input.loc[0, "cpu_vendor"], "Intel")
        self.assertEqual(model.input.loc[0, "gpu_brand"], "Intel")
        self.assertEqual(model.input.loc[0, "has_dedicated_gpu"], 0)
        self.assertEqual(model.input.loc[0, "has_charger"], 1)

    def test_laptop_prediction_supports_optional_price_new_inr(self):
        model = FixedModel()
        payload = {
            "brand": "Asus",
            "model": "TUF Gaming",
            "laptop_type": "Gaming",
            "cpu_family": "Ryzen 7",
            "cpu_generation": 6,
            "ram_gb": 16,
            "storage_type": "SSD+HDD",
            "ssd_gb": 512,
            "ssd_gen": "NVMe Gen 4",
            "hdd_gb": 1000,
            "gpu_raw": "Nvidia GeForce RTX 3050",
            "screen_inches": 15.6,
            "os": "Windows",
            "age_years": 2,
            "condition": "Like New",
            "battery_health_pct": 92,
            "has_charger": True,
            "has_bill": False,
            "warranty_months_left": 0,
            "price_new_inr": 78000,
        }
        with patch.object(main, "laptop_model", model):
            response = self.client.post("/api/predict/laptop", json=payload)

        self.assertEqual(response.status_code, 200)
        self.assertIn("price_new_inr", model.input.columns)
        self.assertEqual(model.input.loc[0, "cpu_vendor"], "AMD")
        self.assertEqual(model.input.loc[0, "gpu_brand"], "Nvidia")
        self.assertEqual(model.input.loc[0, "has_dedicated_gpu"], 1)
        self.assertEqual(model.input.loc[0, "price_new_inr"], 78000.0)

    def test_laptop_rejects_inconsistent_storage_or_model(self):
        base_payload = {
            "brand": "Dell",
            "model": "MacBook Air",
            "laptop_type": "Notebook",
            "cpu_family": "Core i5",
            "cpu_generation": 10,
            "ram_gb": 8,
            "storage_type": "SSD",
            "ssd_gb": 256,
            "ssd_gen": "NVMe Gen 3",
            "hdd_gb": 0,
            "gpu_raw": "Intel UHD Graphics 620",
            "screen_inches": 15.6,
            "os": "Windows",
            "age_years": 4,
            "condition": "Good",
            "battery_health_pct": 80,
            "has_charger": True,
            "has_bill": False,
            "warranty_months_left": 0,
        }
        response = self.client.post("/api/predict/laptop", json=base_payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("model", response.json["error"].lower())

        bad_storage = {**base_payload, "model": "XPS 13", "hdd_gb": 500}
        response2 = self.client.post("/api/predict/laptop", json=bad_storage)
        self.assertEqual(response2.status_code, 400)
        self.assertIn("HDD", response2.json["error"])

    def test_laptop_supports_apple_m_chips_and_rejects_impossible_combos(self):
        model = FixedModel()
        m2_payload = {
            "brand": "Apple",
            "model": "MacBook Air",
            "laptop_type": "Notebook",
            "cpu_family": "Apple M2",
            "ram_gb": 64,
            "storage_type": "SSD",
            "ssd_gb": 4096,
            "ssd_gen": "NVMe Gen 4",
            "hdd_gb": 0,
            "gpu_raw": "Apple Integrated GPU",
            "screen_inches": 13.6,
            "os": "macOS",
            "age_years": 2,
            "condition": "Like New",
            "battery_health_pct": 94,
            "has_charger": True,
            "has_bill": True,
            "warranty_months_left": 0,
        }
        with patch.object(main, "laptop_model", model):
            ok_resp = self.client.post("/api/predict/laptop", json=m2_payload)
        self.assertEqual(ok_resp.status_code, 200)
        self.assertEqual(model.input.loc[0, "cpu_vendor"], "Apple")
        self.assertEqual(model.input.loc[0, "cpu_generation"], 12)
        self.assertEqual(model.input.loc[0, "gpu_brand"], "Apple")

        # Apple cannot have Core i3 or Ryzen
        bad_apple_cpu = {**m2_payload, "cpu_family": "Core i3", "cpu_generation": 8}
        r_i3 = self.client.post("/api/predict/laptop", json=bad_apple_cpu)
        self.assertEqual(r_i3.status_code, 400)

        bad_apple_ryzen = {**m2_payload, "cpu_family": "Ryzen 5", "cpu_generation": 5}
        r_ryzen = self.client.post("/api/predict/laptop", json=bad_apple_ryzen)
        self.assertEqual(r_ryzen.status_code, 400)

        # Windows laptop cannot have Apple M1 or macOS
        bad_dell = {
            "brand": "Dell",
            "model": "XPS 13",
            "laptop_type": "Notebook",
            "cpu_family": "Apple M1",
            "ram_gb": 64,
            "storage_type": "SSD",
            "ssd_gb": 4096,
            "ssd_gen": "NVMe Gen 4",
            "hdd_gb": 0,
            "gpu_raw": "Intel Iris Plus Graphics 640",
            "screen_inches": 13.3,
            "os": "Windows",
            "age_years": 2,
            "condition": "Good",
            "battery_health_pct": 88,
            "has_charger": True,
            "has_bill": False,
            "warranty_months_left": 0,
        }
        r_dell = self.client.post("/api/predict/laptop", json=bad_dell)
        self.assertEqual(r_dell.status_code, 400)

        # Reject non-market RAM / SSD sizes
        bad_ram = {**m2_payload, "ram_gb": 14}
        r_ram = self.client.post("/api/predict/laptop", json=bad_ram)
        self.assertEqual(r_ram.status_code, 400)
        self.assertIn("RAM", r_ram.json["error"])

        bad_ssd = {**m2_payload, "ssd_gb": 300}
        r_ssd = self.client.post("/api/predict/laptop", json=bad_ssd)
        self.assertEqual(r_ssd.status_code, 400)
        self.assertIn("SSD", r_ssd.json["error"])

        bad_ssd_gen = {**m2_payload, "ssd_gen": "SATA SSD"}
        r_gen = self.client.post("/api/predict/laptop", json=bad_ssd_gen)
        self.assertEqual(r_gen.status_code, 400)
        self.assertIn("SSD generation", r_gen.json["error"])

    def test_model_failure_returns_server_error(self):
        with patch.object(main, "phone_model", FixedModel(fail=True)):
            response = self.client.post(
                "/api/phone/predict",
                json={
                    "brand": "Apple",
                    "model": "iPhone 13",
                    "age_years": 3,
                    "ram_gb": 4,
                    "storage_gb": 128,
                    "display_hz": 60,
                    "battery_health_pct": 85,
                    "camera_mp": 48,
                    "condition": "Good",
                    "screen_crack": "No",
                    "box": "Yes",
                    "charger": "Yes",
                    "invoice": "Yes",
                    "warranty": "No",
                    "network": "5G",
                    "repair_history": "None",
                },
            )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.json["error"],
            "The prediction model could not process this request.",
        )


if __name__ == "__main__":
    unittest.main()
