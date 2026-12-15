import json
import unittest
from pathlib import Path

from .qnx import inventory, vspec_entry, vss_leaf
from .run import analyze


class QNXAdapterTests(unittest.TestCase):
    def test_inventory_is_scope_limited(self):
        artifact = b'// MsgReply(x);\n"MsgSend(x)";\nMsgReceive(chid, p, n, 0);\n'
        report = inventory(artifact, "example.c")
        self.assertEqual(report["status"], "UNKNOWN")
        self.assertEqual(
            report["facts"],
            [{"symbol": "MsgReceive", "kind": "call-or-declaration", "line": 3}],
        )

    def test_vss_projection_requires_bounds_and_uniqueness(self):
        signal = {
            "type": "actuator",
            "datatype": "uint8",
            "unit": "percent",
            "min": 0,
            "max": 100,
            "uuid": "fixture",
        }
        raw = json.dumps({"Volume": signal}, indent=2).encode()
        self.assertEqual(vss_leaf(raw, "Volume", "fixture")["max"], 100)
        for changed in [{"datatype": "float"}, {"max": 256}, {"unit": None}]:
            with self.assertRaises(ValueError):
                vss_leaf(
                    json.dumps({"Volume": dict(signal, **changed)}).encode(),
                    "Volume",
                    "fixture",
                )

    def test_derived_qpp_edge_is_used_by_kernel(self):
        model = json.loads(Path("evidence/qnx-qpp-pair.json").read_text())
        self.assertEqual(analyze(model)["status"], "PASS")
        link = model["links"][0]
        revision = next(iter(link["accepts"]))
        link["accepts"][revision]["unit"] = "rpm"
        self.assertEqual(analyze(model)["status"], "NO_STRATEGY")

    def test_vspec_direct_entry(self):
        raw = b"A:\n  datatype: uint8\nB:\n  datatype: float\n"
        fact = vspec_entry(raw, "A", "example.vspec", "fixture")
        self.assertEqual(fact["fields"], {"datatype": "uint8"})
        self.assertEqual(fact["source"]["line"], 1)

    def test_octet_projection_rejects_preprocessing_and_copies(self):
        from .qnxlayout import projection

        m = projection(b"uint8_t packet[8];", "fixture.h", "fixture", "field", "packet")
        self.assertEqual(m["octets"], 8)
        for raw in (
            b"#if 0\nuint8_t packet[8];\n#endif",
            b"// uint8_t packet[8];",
            b'"uint8_t packet[8];"',
            b"uint8_t packet[n];",
        ):
            with self.assertRaises(ValueError):
                projection(raw, "fixture.h", "fixture", "field", "packet")
        with self.assertRaises(ValueError):
            projection(
                b"memcpy(p, x->packet, 8);", "fixture.c", "fixture", "copy", "packet"
            )

    def test_reverification_rejects_modified_solver_constraint(self):
        from unittest.mock import patch
        from .qnxlayout import bind_layout, reverify

        template = json.loads(Path("evolution/qnx-mbox-template.json").read_text())
        selectors = json.loads(Path("evolution/qnx-mbox-selectors.json").read_text())
        with patch("evolution.qnxlayout.git_blob", return_value=b"uint8_t address[6];"):
            for row in selectors["accepts"].values():
                row["mode"] = "field"
            bound = bind_layout(template, "/fixture", "mac-payload", selectors)
            self.assertTrue(reverify(bound, "/fixture", "mac-payload"))
            row = next(iter(bound["links"][0]["accepts"].values()))
            row["max"] += 1
            self.assertFalse(reverify(bound, "/fixture", "mac-payload"))
