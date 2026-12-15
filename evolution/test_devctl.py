import unittest

from .devctl import Command, request_status


class Devctl(unittest.TestCase):
    def test_write_requires_actual_bytes(self):
        cmd = Command("to", "example-class", "example-command", 4)
        self.assertEqual(request_status(cmd, cmd, 4, 20, 16), "PASS")
        self.assertEqual(request_status(cmd, cmd, 4, 17, 16), "FAIL")
        self.assertEqual(request_status(cmd, cmd, 4, 15, 16), "FAIL")
        self.assertEqual(request_status(cmd, cmd, 3, 20, 16), "FAIL")

    def test_output_only_contract(self):
        cmd = Command("from", "example-class", "example-command", 4)
        self.assertEqual(request_status(cmd, cmd, 4, 16, 16), "PASS")
        self.assertEqual(request_status(cmd, cmd, 4, 20, 16), "FAIL")
        other = Command("both", cmd.device_class, cmd.subtype, 4)
        self.assertEqual(request_status(cmd, other, 4, 16, 16), "FAIL")

    def test_unsupported_command(self):
        cmd = Command("opaque", "example-class", "example-command", 4)
        self.assertEqual(request_status(cmd, cmd, 4, 20, 16), "UNKNOWN")
