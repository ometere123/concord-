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
