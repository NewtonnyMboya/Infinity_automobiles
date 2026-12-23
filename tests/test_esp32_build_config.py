from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/iae-ci.yml").read_text(encoding="utf-8")
SKETCH = (ROOT / "firmware/esp32/telemetry/telemetry.ino").read_text(encoding="utf-8")


class Esp32BuildConfigurationTests(unittest.TestCase):
    def test_cli_and_esp32_core_versions_are_pinned(self):
        self.assertIn("arduino-cli_1.1.1_Linux_64bit.tar.gz", WORKFLOW)
        self.assertIn("esp32:esp32@3.0.7", WORKFLOW)

    def test_generic_esp32_target_is_compiled_with_warnings(self):
        self.assertIn("--fqbn esp32:esp32:esp32 --warnings all", WORKFLOW)
        self.assertIn("firmware/esp32/telemetry", WORKFLOW)

    def test_build_job_checks_out_exact_event_sha(self):
        self.assertGreaterEqual(WORKFLOW.count('test "$(git rev-parse HEAD)" = "$GITHUB_SHA"'), 2)

    def test_runtime_protocol_remains_v1(self):
        self.assertIn("IA02 schema v1", SKETCH)
        self.assertIn("IA02::parsePacket(line", SKETCH)
        self.assertNotIn("parsePacketV2", SKETCH)


if __name__ == "__main__":
    unittest.main()
