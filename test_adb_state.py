import unittest

from adb_state import summarize

HEADER = "List of devices attached\n"


class AdbTests(unittest.TestCase):
    def test_single(self):
        result = summarize("* daemon started successfully *\n" + HEADER + "demo\tdevice product:fake")
        self.assertTrue(result["ready"])
        self.assertNotIn("demo", str(result))

    def test_multiple(self):
        result = summarize(HEADER + "a device\nb offline\nc unauthorized")
        self.assertFalse(result["ready"])
        self.assertEqual([d["state"] for d in result["devices"]], ["device", "offline", "unauthorized"])

    def test_permissions(self):
        self.assertEqual(summarize(HEADER + "???? no permissions (udev)")["devices"][0]["state"], "no permissions")

    def test_empty(self):
        self.assertFalse(summarize(HEADER)["ready"])

    def test_unrecognized(self):
        self.assertNotIn("secret", str(summarize(HEADER + "secret private-data")))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            summarize("adb: command not found")
