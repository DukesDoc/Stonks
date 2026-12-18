from datetime import datetime, timezone
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import io
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

loader = SourceFileLoader("stock", str(Path(__file__).with_name("stock")))
spec = spec_from_loader(loader.name, loader)
stock_price = module_from_spec(spec)
loader.exec_module(stock_price)


def timestamp(day):
    return int(datetime.fromisoformat(day + "T14:30:00+00:00").timestamp())


def chart():
    return {
        "meta": {
            "currency": "USD",
            "longName": "Akamai Technologies, Inc.",
            "shortName": "Akamai",
            "exchangeTimezoneName": "America/New_York",
            "regularMarketTime": timestamp("2026-12-17"),
            "regularMarketPrice": 110,
            "firstTradeDate": timestamp("2020-01-01"),
        },
        "timestamp": [
            timestamp("2025-12-18"),
            timestamp("2025-12-19"),
            timestamp("2026-12-17"),
        ],
        "indicators": {
            "quote": [{
                "open": [90, 100, 100],
                "high": [999, 120, 115],
                "low": [1, 80, 95],
            }]
        },
    }


class StockPriceTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 17, 20, tzinfo=timezone.utc)

    def test_52_week_window_includes_boundary_and_change_since_open(self):
        result = stock_price.summarize(chart(), self.now)
        self.assertEqual(str(result["start"]), "2025-12-19")
        self.assertEqual((result["low"], result["high"]), (80, 120))
        self.assertEqual(result["change"], 10)
        self.assertEqual(result["days"], 2)

    def test_weekend_uses_last_session_open(self):
        result = stock_price.summarize(
            chart(), datetime(2026, 12, 19, 20, tzinfo=timezone.utc)
        )
        self.assertEqual(result["opening"], 100)

    def test_partial_history_is_reported(self):
        data = chart()
        data["meta"]["firstTradeDate"] = timestamp("2026-12-01")
        self.assertTrue(stock_price.summarize(data, self.now)["partial"])

    def test_company_name_fallbacks(self):
        data = chart()
        self.assertEqual(stock_price.summarize(data, self.now)["name"], "Akamai Technologies, Inc.")
        data["meta"]["longName"] = ""
        self.assertEqual(stock_price.summarize(data, self.now)["name"], "Akamai")
        del data["meta"]["shortName"]
        self.assertEqual(stock_price.summarize(data, self.now)["name"], "Unavailable")

    def test_missing_data_or_mismatched_session_fails(self):
        data = chart()
        data["indicators"]["quote"][0]["high"][-1] = None
        with self.assertRaisesRegex(ValueError, "high"):
            stock_price.summarize(data, self.now)
        data = chart()
        data["meta"]["regularMarketTime"] = timestamp("2026-12-16")
        with self.assertRaisesRegex(ValueError, "different trading days"):
            stock_price.summarize(data, self.now)

    def test_http_failure_is_explicit(self):
        error = HTTPError("https://example.com", 404, "Not Found", {}, None)
        with patch.object(stock_price, "urlopen", side_effect=error):
            with self.assertRaisesRegex(ValueError, "HTTP 404"):
                stock_price.fetch_chart("INVALID")

    def test_change_color_and_plain_output(self):
        for change, tty, no_color, expected in (
            (10, True, "", "\033[32m+10.00%\033[0m"),
            (-10, True, "", "\033[31m-10.00%\033[0m"),
            (0, True, "", "+0.00%"),
            (10, False, "", "+10.00%"),
            (-10, True, "1", "-10.00%"),
        ):
            with self.subTest(change=change, tty=tty, no_color=no_color):
                result = stock_price.summarize(chart(), self.now)
                result["change"] = change
                output = io.StringIO()
                with patch.object(stock_price.sys, "argv", ["stock", "AKAM"]), \
                     patch.object(stock_price, "fetch_chart"), \
                     patch.object(stock_price, "summarize", return_value=result), \
                     patch.object(stock_price.sys, "stdout", output), \
                     patch.object(output, "isatty", return_value=tty), \
                     patch.dict(stock_price.os.environ, {"NO_COLOR": no_color, "TERM": "xterm"}):
                    self.assertEqual(stock_price.main(), 0)
                self.assertIn(f"Change since open:  {expected}\n", output.getvalue())
                self.assertIn("Company:            Akamai Technologies, Inc.\n", output.getvalue())


if __name__ == "__main__":
    unittest.main()
