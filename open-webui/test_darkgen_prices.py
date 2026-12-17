"""Offline checks for the Workspace tool. No connections or Open WebUI installation."""
import inspect
import io
import json
import unittest
from http.client import HTTPSConnection
from unittest.mock import patch


def catalog():
    common = dict(category="image", billingUnit="per_image", isEnabled=True)
    return [
        dict(common, id="google/nano-banana-2", maxResolution="2K", retailUnitUsd=0.022),
        dict(common, id="google/nano-banana-pro", maxResolution="4K", retailUnitUsd=0.042),
    ]


class PriceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Exercise the actual HTTP request encoder and response parser without a socket.
        self.requests = []
        self.status, self.mime, self.body = 200, "application/json", None
        self.extra_length = 0
        self.models = catalog()

        def connect(conn):
            self.assertEqual((conn.host, conn.port), ("darkgen.ai", 443))
            self.assertTrue(0 < conn.timeout <= 10)
            conn.sock = self

        self.enterContext(patch.object(HTTPSConnection, "connect", connect))
        from darkgen_prices import Tools
        self.tools = Tools()
        self.assertEqual(self.requests, [])

    def sendall(self, data):
        self.requests.append(data)

    def close(self):
        pass

    def makefile(self, mode):
        body = self.body if self.body is not None else json.dumps({"models": self.models}).encode()
        headers = (f"HTTP/1.1 {self.status} Status\r\nContent-Type: {self.mime}\r\n"
                   f"Location: https://example.invalid/unsafe\r\nContent-Length: {len(body) + self.extra_length}\r\n\r\n")
        return io.BytesIO(headers.encode() + body)

    def test_only_one_async_function_with_an_integer_count(self):
        methods = [n for n, f in inspect.getmembers(self.tools, callable) if not n.startswith("_")]
        self.assertEqual(methods, ["compare_darkgen_prices"])
        method = self.tools.compare_darkgen_prices
        self.assertTrue(inspect.iscoroutinefunction(method))
        sig = inspect.signature(method)
        self.assertEqual(list(sig.parameters), ["images"])
        self.assertEqual((sig.parameters["images"].annotation, sig.parameters["images"].default), (int, 1))
        self.assertIs(sig.return_annotation, str)
        self.assertIn(":param images:", inspect.getdoc(method))

    async def test_real_request_carries_neither_input_nor_credentials(self):
        await self.tools.compare_darkgen_prices(789)
        self.assertEqual(len(self.requests), 1)
        head, body = self.requests[0].split(b"\r\n\r\n")
        self.assertEqual(body, b"")
        self.assertEqual(head.splitlines()[0], b"GET /api/v1/models HTTP/1.1")
        self.assertLessEqual(set(head.splitlines()[1:]), {
            b"Host: darkgen.ai", b"Accept-Encoding: identity", b"Accept: application/json"
        })

    async def test_per_image_and_batch_usd_for_every_supported_pair(self):
        output = await self.tools.compare_darkgen_prices(10)
        for row in ["Nano Banana 2 | 1K | $0.022 | $0.22", "Nano Banana 2 | 2K | $0.0319 | $0.319",
                    "Nano Banana Pro | 1K | $0.042 | $0.42", "Nano Banana Pro | 2K | $0.0609 | $0.609",
                    "Nano Banana Pro | 4K | $0.0924 | $0.924"]:
            self.assertIn(row, output)
        self.assertNotIn("Nano Banana 2 | 4K | $", output)

    async def test_changed_rates_follow_ids_instead_of_catalog_order(self):
        self.models[0].update(retailUnitUsd=0.01, displayName="UNTRUSTED")
        self.models.reverse()
        output = await self.tools.compare_darkgen_prices(2)
        self.assertIn("Nano Banana 2 | 2K | $0.0145 | $0.029", output)
        self.assertNotIn("UNTRUSTED", output)

    async def test_invalid_images_never_request_the_catalog(self):
        for value in (True, 1.5, "12", None, 0, -1, 10001):
            self.assertNotIn("$", await self.tools.compare_darkgen_prices(value))
        self.assertEqual(self.requests, [])

    async def test_invalid_or_ambiguous_prices_refuse_the_entire_estimate(self):
        for changes in ({"retailUnitUsd": v} for v in (None, True, 0, -1, "0.2", float("nan"), 1e99)):
            self.models = catalog()
            self.models[1].update(changes)
            self.assertNotIn("$", await self.tools.compare_darkgen_prices())
        for changes in (dict(category="video"), dict(isEnabled=False), dict(billingUnit="per_second"),
                        dict(maxResolution="1K")):
            self.models = catalog()
            self.models[0].update(changes)
            self.assertNotIn("$", await self.tools.compare_darkgen_prices())
        for self.models in (catalog()[1:], catalog() + catalog(), None, [None]):
            self.assertNotIn("$", await self.tools.compare_darkgen_prices())

    async def test_redirects_and_http_errors_stop_at_first_response(self):
        for self.status in (301, 302, 307, 308, 401, 429, 500):
            self.requests.clear()
            self.assertNotIn("$", await self.tools.compare_darkgen_prices())
            self.assertEqual(len(self.requests), 1)

    async def test_malformed_and_oversized_responses_do_not_leak_data(self):
        for self.body in (b"<untrusted>", b"[]", b"{}", b" " * 1048577 + json.dumps({"models": catalog()}).encode()):
            result = await self.tools.compare_darkgen_prices()
            self.assertNotIn("untrusted", result)
            self.assertNotIn("$", result)
        self.body, self.mime = None, "text/html"
        self.assertNotIn("$", await self.tools.compare_darkgen_prices())

    async def test_network_failure_does_not_disclose_exception_or_use_stale_prices(self):
        self.assertIn("$", await self.tools.compare_darkgen_prices())
        with patch.object(HTTPSConnection, "connect", side_effect=TimeoutError("private")):
            result = await self.tools.compare_darkgen_prices()
        self.assertNotIn("private", result)
        self.assertNotIn("$", result)


    async def test_conflicting_price_fields_are_rejected(self):
        raw = json.dumps({"models": catalog()})
        self.body = raw.replace('"retailUnitUsd": 0.022', '"retailUnitUsd": 0.9, "retailUnitUsd": 0.022').encode()
        self.assertNotIn("$", await self.tools.compare_darkgen_prices())

    async def test_truncated_response_cannot_produce_a_partial_quote(self):
        self.extra_length = 100
        self.assertNotIn("$", await self.tools.compare_darkgen_prices())
