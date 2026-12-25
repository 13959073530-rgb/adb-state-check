import unittest

from adb_state import snapshots, summarize

HEADER = "List of devices attached\n"


class AdbTests(unittest.TestCase):
    def test_error_overrides_stale_device(self):
        result = summarize(HEADER + "demo device\nadb: failed to connect to private-host")
        self.assertFalse(result["ready"])
        self.assertEqual(result["error"], "adb_command_failed")
        self.assertNotIn("private-host", str(result))
        self.assertEqual(result["devices"], [])

    def test_server_failure_without_header(self):
        self.assertEqual(summarize("* failed to start daemon")["error"], "adb_command_failed")

    def test_recovery_after_windows_error(self):
        text = HEADER + "adb.exe: error: protocol fault\n" + HEADER + "demo device"
        first, last = snapshots(text)
        self.assertIn("error", first)
        self.assertTrue(last["ready"])
        self.assertNotIn("error", last)

    def test_daemon_started_is_not_failure(self):
        self.assertTrue(summarize(HEADER + "* daemon started successfully *\ndemo device")["ready"])

    def test_reconnect(self):
        text = HEADER + "demo offline\n" + HEADER + "demo device\n"
        self.assertTrue(summarize(text)["ready"])
        history = list(snapshots(text))
        self.assertEqual([s["ready"] for s in history], [False, True])
        self.assertNotIn("demo", str(history))

    def test_disconnect(self):
        text = HEADER + "demo device\n" + HEADER
        self.assertEqual(summarize(text), {"devices": [], "ready": False})

    def test_repeated_empty_lists(self):
        self.assertEqual(len(list(snapshots(HEADER * 3))), 3)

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
