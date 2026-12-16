import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd

from modules import data


class MonthlyPricesTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        root = Path(self.temp_dir.name)
        self.gold_path = root / "or.csv"
        self.silver_path = root / "argent.csv"
        self.gold_path.write_text(
            "Date,Price\n2026-10-01,3900\n2026-11-01,4000\n2026-12-01,4100\n",
            encoding="utf-8",
        )
        self.silver_path.write_text(
            "date,price_usd_per_troy_ounce\n2026-10-01,48\n2026-11-01,49\n2026-12-01,50\n",
            encoding="utf-8",
        )

        self.gold_path_patch = patch.object(data, "GOLD_CSV_PATH", self.gold_path)
        self.silver_path_patch = patch.object(data, "SILVER_CSV_PATH", self.silver_path)
        self.metals_patch = patch.dict(
            data.METALS,
            {
                "Or": {"symbol": "XAU", "pair": "XAU/USD", "path": self.gold_path},
                "Argent": {"symbol": "XAG", "pair": "XAG/USD", "path": self.silver_path},
            },
        )
        self.gold_path_patch.start()
        self.silver_path_patch.start()
        self.metals_patch.start()
        self.addCleanup(self.gold_path_patch.stop)
        self.addCleanup(self.silver_path_patch.stop)
        self.addCleanup(self.metals_patch.stop)

    def test_load_prices_reads_monthly_csvs_without_api_requests(self):
        with patch.object(data.requests, "get", side_effect=AssertionError("API must not be called")):
            prices, sources = data.load_prices(10, end=date(2026, 12, 16))

        self.assertEqual(len(prices), 3)
        self.assertEqual(prices.index.day.tolist(), [1, 1, 1])
        self.assertEqual(prices.iloc[-1].to_dict(), {"Or": 4100.0, "Argent": 50.0})
        self.assertEqual(sources["Or"], "or.csv (mensuel)")

    def test_update_replaces_current_month_with_month_to_date_averages(self):
        def fake_get(_url, params, headers, timeout):
            self.assertEqual(headers["X-API-KEY"], "test-key")
            self.assertEqual(timeout, 30)
            self.assertEqual(params["start_date"], "2026-12-01")
            self.assertEqual(params["end_date"], "2026-12-16")
            symbol = params["currencies"]
            rates = {
                "2026-12-01": {f"USD{symbol}": 4100 if symbol == "XAU" else 50},
                "2026-12-16": {f"USD{symbol}": 4200 if symbol == "XAU" else 54},
            }
            response = Mock()
            response.json.return_value = {"success": True, "rates": rates}
            return response

        with (
            patch.object(data, "_metalprice_api_key", return_value="test-key"),
            patch.object(data.requests, "get", side_effect=fake_get) as mock_get,
        ):
            averages = data.update_monthly_prices(today=date(2026, 12, 16))

        self.assertEqual(mock_get.call_count, 2)
        self.assertEqual(
            {call.kwargs["params"]["currencies"] for call in mock_get.call_args_list},
            {"XAU", "XAG"},
        )
        self.assertEqual(averages, {"Or": 4150.0, "Argent": 52.0})

        gold = pd.read_csv(self.gold_path)
        silver = pd.read_csv(self.silver_path)
        self.assertEqual(gold.iloc[-1].to_dict(), {"Date": "2026-12-01", "Price": 4150.0})
        self.assertEqual(
            silver.iloc[-1].to_dict(),
            {"date": "2026-12-01", "price_usd_per_troy_ounce": 52.0},
        )
        self.assertEqual(len(gold), 3)
        self.assertEqual(len(silver), 3)

    def test_api_failure_does_not_modify_either_csv(self):
        original_gold = self.gold_path.read_bytes()
        original_silver = self.silver_path.read_bytes()
        response = Mock()
        response.json.return_value = {
            "success": True,
            "rates": {"2026-12-01": {"USDXAU": 4100}},
        }

        with (
            patch.object(data, "_metalprice_api_key", return_value="test-key"),
            patch.object(
                data.requests,
                "get",
                side_effect=[response, data.requests.ConnectionError("offline")],
            ),
        ):
            with self.assertRaises(RuntimeError):
                data.update_monthly_prices(today=date(2026, 12, 16))

        self.assertEqual(self.gold_path.read_bytes(), original_gold)
        self.assertEqual(self.silver_path.read_bytes(), original_silver)


if __name__ == "__main__":
    unittest.main()
