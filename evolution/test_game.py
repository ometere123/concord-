import unittest, json, copy
from pathlib import Path
from .run import analyze, check, replay
from .catalog import bind


class Game(unittest.TestCase):
    def setUp(self):
        self.m = json.loads(Path("evolution/sample.json").read_text())

    def test_seed(self):
        r = analyze(self.m)
        self.assertTrue(r["replayed"] and r["checked"])
        self.assertEqual(r["certificate"]["root"]["move"], "client")
        self.assertEqual(r["witness"]["pair"], [1, 2])
        r["witness"]["events"].pop()
        self.assertFalse(replay(self.m, r["witness"]))

    def test_mutate(self):
        total = 0
        for i in range(32):
            m = dict(self.m, observe=True)
            m["clients"][0]["max"] = i % 10 + 1
            m["servers"][1]["max"] = 10 + i
            cert = analyze(m)["certificate"]
            for depth in range(3):
                for change in (
                    "cycle",
                    "pair",
                    "move",
                    "branch",
                    "action",
                    "worlds",
                    "digest",
                ):
                    bad = copy.deepcopy(cert)
                    n = bad["root"]
                    for _ in range(depth):
                        n = n["next"]
                    obs = n["observations"]
                    if change == "cycle":
                        n["next"] = n
                    if change == "pair":
                        n["pair"].reverse()
                        n["pair"][0] = 9
                    if change == "move":
                        n["move"] = "finish" if depth < 2 else "client"
                    if change == "branch":
                        del obs["committed"]
                    if change == "action":
                        obs["absent"]["action"] = "skip"
                    if change == "worlds":
                        obs["absent"]["worlds"] = [1]
                    if change == "digest":
                        bad["digest"] = "0" * 64
                    self.assertFalse(check(m, bad))
                    total += 1
        self.assertEqual(total, 672)

    def test_negative(self):
        for field, v in [("wire", "u16le"), ("unit", "rpm"), ("max", 1)]:
            m = copy.deepcopy(self.m)
            m["servers"][1][field] = v
            self.assertEqual(analyze(m)["status"], "NO_STRATEGY")
        self.m["servers"][1]["wire"] = None
        self.assertEqual(analyze(self.m)["status"], "UNKNOWN")

    def test_catalog(self):
        a = b'{"Speed":{"type":"sensor","unit":"km/h","datatype":"float"}}'
        self.assertTrue(analyze(bind(self.m, a, a, "Speed"))["checked"])
        self.assertEqual(
            analyze(bind(self.m, a, a.replace(b"km/h", b"m/s"), "Speed"))["status"],
            "NO_STRATEGY",
        )

    def test_observation(self):
        self.m["allowC"] = False
        self.assertEqual(analyze(self.m)["status"], "NO_STRATEGY")
        self.m["observe"] = True
        self.assertTrue(analyze(self.m)["checked"])
