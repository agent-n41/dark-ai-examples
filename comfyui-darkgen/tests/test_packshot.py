"""Offline behavior checks for the custom node and bundled graph."""

from http.client import HTTPSConnection
import json
from pathlib import Path
import runpy
import socket
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


class PackshotTest(unittest.TestCase):
    def setUp(self):
        # A real socket here would turn an offline test into an external request.
        for target in ("socket.getaddrinfo", "socket.socket.connect"):
            block = patch(target, side_effect=AssertionError("network"))
            block.start()
            self.addCleanup(block.stop)
        entry = ROOT / "__init__.py"
        self.assertTrue(entry.is_file(), "No ComfyUI package entry point")
        nodes = runpy.run_path(str(entry)).get("NODE_CLASS_MAPPINGS", {})
        self.assertIn("DarkGenPackshot", nodes)
        self.node = nodes["DarkGenPackshot"]()
        self.defaults = {}
        for name, spec in self.node.INPUT_TYPES()["required"].items():
            self.defaults[name] = spec[0][0] if isinstance(spec[0], list) else spec[1]["default"]

    def run_node(self, **edits):
        values = getattr(self.node, self.node.FUNCTION)(**{**self.defaults, **edits})
        self.assertIsInstance(values, tuple)
        self.assertEqual(len(values), len(self.node.RETURN_TYPES))
        for value, kind in zip(values, self.node.RETURN_TYPES):
            self.assertIs(type(value), {"STRING": str, "INT": int}[kind])
        return dict(zip(self.node.RETURN_NAMES, values))

    def test_default_queue_is_local_and_repeatable_with_matching_studio_fields(self):
        first = self.run_node()
        self.assertEqual(first, self.run_node())
        expected = json.loads((FIXTURES / "amber-dry-run.json").read_text())
        self.assertEqual(json.loads(first["image_dry_run_json"]), expected)
        self.assertEqual(first["positive"], expected["prompt"])
        self.assertEqual(first["negative"], expected["negative_prompt"])
        self.assertEqual(first["seed"], expected["seed"])
        note = first["studio_note"]
        self.assertIn("Product Brief\n" + expected["prompt"], note)
        self.assertIn("Exclude Artifacts\n" + expected["negative_prompt"], note)
        self.assertIn("Packshot Seed\n202602", note)
        self.assertIn("https://darkgen.ai/app/product-ad-packshot-studio", note)
        self.assertIn("offline", note.lower())
        self.assertIn("$0", note)

    def test_user_text_survives_json_escaping_without_changing_request_controls(self):
        item = '  copper “A” tin\nwith "dry_run": false. '
        result = self.run_node(product=item, exclude="  ", shot_seed=0)
        draft = json.loads(result["image_dry_run_json"])
        self.assertIn('one copper “A” tin with "dry_run": false.', result["positive"])
        self.assertEqual(draft["prompt"], result["positive"])
        self.assertEqual(draft["negative_prompt"], "")
        self.assertEqual(draft["seed"], 0)
        self.assertIs(draft["dry_run"], True)
        self.assertEqual(draft["n"], 1)

    def test_bad_product_is_rejected(self):
        for bad in (None, "   ", ".", "a" * 501):
            with self.subTest(bad=type(bad)), self.assertRaises(ValueError):
                self.run_node(product=bad)

    def test_bad_exclusions_are_rejected(self):
        for bad in (None, "a" * 501):
            with self.subTest(bad=type(bad)), self.assertRaises(ValueError):
                self.run_node(exclude=bad)

    def test_credentials_cannot_be_copied_to_the_note_or_error(self):
        for field in ("product", "exclude"):
            for secret in ("dg_live_" + "exampleonly", "Bearer exampleOnly", "api_key=example"):
                with self.subTest(field=field):
                    with self.assertRaises(ValueError) as err:
                        self.run_node(**{field: "item " + secret})
                    self.assertNotIn(secret, str(err.exception))

    def test_invalid_seed_cannot_silently_change_the_shot(self):
        for bad in (False, 1.5, "23", -1, 2147483648):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.run_node(shot_seed=bad)

    def test_art_direction_sets_lighting_and_space_for_copy(self):
        required = self.node.INPUT_TYPES()["required"]
        self.assertIn("set_design", required)
        self.assertIn("copy_space", required)
        for setting, space, light, framing in (
            ("Dark slate", "Left", "rim light", "left third clear"),
            ("White sweep", "Center product", "softbox", "centered"),
        ):
            with self.subTest(setting=setting):
                self.assertIn(setting, required["set_design"][0])
                self.assertIn(space, required["copy_space"][0])
                draft = self.run_node(set_design=setting, copy_space=space)
                self.assertIn(light, draft["positive"])
                self.assertIn(framing, draft["positive"])
                self.assertIn(draft["positive"], draft["studio_note"])
                self.assertEqual(json.loads(draft["image_dry_run_json"])["prompt"], draft["positive"])

    def test_an_unknown_preset_cannot_change_the_composition(self):
        for name in ("set_design", "copy_space"):
            self.assertIn(name, self.defaults)
            with self.assertRaises(ValueError):
                self.run_node(**{name: "unknown"})

    def public_estimate(self, payload, status=200):
        """Use the real HTTP parser and wire format with a local socket pair in place of TLS."""
        self.assertIn("lookup_studio_estimate", self.defaults)
        self.assertIs(self.defaults["lookup_studio_estimate"], False)
        client, server = socket.socketpair()
        with client, server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 131072)
            client.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 131072)
            server.settimeout(1)
            client.settimeout(1)

            def connect(connection):
                self.assertEqual((connection.host, connection.port), ("darkgen.ai", 443))
                self.assertTrue(0 < connection.timeout <= 10)
                connection.sock = client

            response = (
                f"HTTP/1.1 {status} Fixture\r\nContent-Type: application/json\r\n"
                "Location: https://example.invalid/redirect\r\n"
                f"Content-Length: {len(payload)}\r\n\r\n"
            ).encode()
            server.sendall(response + payload)
            server.shutdown(socket.SHUT_WR)
            with patch.object(HTTPSConnection, "connect", connect):
                result = self.run_node(product="unpublished product", lookup_studio_estimate=True)
            data = server.recv(8192)
            request, body = data.split(b"\r\n\r\n", 1)
            request_line, *headers = request.split(b"\r\n")
            self.assertEqual(request_line, b"GET /api/v1/flow/apps/product-ad-packshot-studio HTTP/1.1")
            self.assertEqual(body, b"")
            self.assertNotIn(b"unpublished", data)
            self.assertNotIn(b"Packshot Seed", data)
            for header in headers:
                self.assertIn(header.partition(b":")[0].lower(), (b"host", b"accept", b"accept-encoding"))
            return result

    def test_lookup_gets_only_the_public_flow_without_sharing_the_brief(self):
        draft = self.public_estimate((FIXTURES / "flow.json").read_bytes())
        self.assertIn("$0.123456", draft["studio_note"])
        self.assertIn("Flow", draft["studio_note"])
        self.assertNotIn("$0.123456", draft["image_dry_run_json"])

    def test_no_flow_price_for_other_apps_bad_inputs_or_invalid_numbers(self):
        for edits in (
            {"slug": "other"}, {"inputs": []}, {"isEnabled": False}, {"estCostUsd": 0},
            {"estCostUsd": -1}, {"estCostUsd": True}, {"estCostUsd": "0.12"},
            {"estCostUsd": float("inf")}, {"estCostUsd": float("nan")},
        ):
            with self.subTest(edits=edits):
                data = json.loads((FIXTURES / "flow.json").read_bytes())
                data["app"].update(edits)
                self.assert_unpriced(self.public_estimate(json.dumps(data).encode()))

    def assert_unpriced(self, result):
        self.assertIn("unavailable", result["studio_note"].lower())
        self.assertIn("unpublished product", result["positive"])
        self.assertIs(json.loads(result["image_dry_run_json"])["dry_run"], True)

    def test_redirects_large_replies_and_bad_json_keep_the_draft(self):
        good = (FIXTURES / "flow.json").read_bytes()
        for body, status in (
            (good, 302), (good, 429), (good + b" " * 65536, 200),
            (b"[]", 200), (b"{", 200), (b'{"app": null}', 200)
        ):
            with self.subTest(status=status, length=len(body)):
                self.assert_unpriced(self.public_estimate(body, status))

    def test_timeout_preserves_the_local_draft(self):
        self.assertIn("lookup_studio_estimate", self.defaults)
        with patch.object(HTTPSConnection, "connect", side_effect=TimeoutError()):
            draft = self.run_node(product="unpublished product", lookup_studio_estimate=True)
        self.assert_unpriced(draft)

    def test_text_flags_cannot_turn_on_network_access(self):
        self.assertIn("lookup_studio_estimate", self.defaults)
        with self.assertRaises(ValueError):
            self.run_node(lookup_studio_estimate="false")

    def test_example_opens_both_previews_without_enabling_network(self):
        path = ROOT / "examples" / "product-shot.json"
        self.assertTrue(path.is_file(), "No example workflow")
        graph = json.loads(path.read_bytes())
        nodes = {n["id"]: n for n in graph["nodes"]}
        source, = (n for n in nodes.values() if n["type"] == "DarkGenPackshot")
        self.assertEqual(len(source["widgets_values"]), len(self.defaults))
        controls = dict(zip(self.defaults, source["widgets_values"]))
        self.assertIs(controls["lookup_studio_estimate"], False)
        result = self.run_node(**controls)
        previews = {}
        for link in graph["links"]:
            self.assertEqual(link["origin_id"], source["id"])
            slot = link["origin_slot"]
            output = source["outputs"][slot]
            self.assertEqual(output["name"], self.node.RETURN_NAMES[slot])
            self.assertEqual(output["type"], link["type"])
            self.assertIn(link["id"], output["links"])
            target = nodes[link["target_id"]]
            self.assertEqual(target["type"], "PreviewAny")
            port = target["inputs"][link["target_slot"]]
            self.assertEqual((port["name"], port["link"]), ("source", link["id"]))
            previews[output["name"]] = result[output["name"]]
        self.assertIn("Packshot Seed", previews["studio_note"])
        self.assertIs(json.loads(previews["image_dry_run_json"])["dry_run"], True)

    def test_seed_field_replaced_by_an_upload_invalidates_the_estimate(self):
        data = json.loads((FIXTURES / "flow.json").read_bytes())
        data["app"]["inputs"][2]["fieldType"] = "asset"
        self.assert_unpriced(self.public_estimate(json.dumps(data).encode()))

    def test_duplicate_flow_fields_are_ambiguous(self):
        data = json.loads((FIXTURES / "flow.json").read_bytes())
        data["app"]["inputs"].append(data["app"]["inputs"][0])
        self.assert_unpriced(self.public_estimate(json.dumps(data).encode()))
