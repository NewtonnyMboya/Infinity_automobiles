import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/build/esp32_build_manifest.py"
SKETCH = ROOT / "firmware/esp32/telemetry/telemetry.ino"


class Esp32BuildManifestTests(unittest.TestCase):
    def run_manifest(self, build_dir, output):
        return subprocess.run(
            [
                sys.executable, str(SCRIPT),
                "--build-dir", str(build_dir),
                "--sketch", str(SKETCH),
                "--output", str(output),
                "--cli-version", "1.1.1",
                "--core-version", "3.0.7",
                "--fqbn", "esp32:esp32:esp32",
            ],
            capture_output=True, text=True, check=False,
        )

    def test_manifest_hashes_source_and_all_build_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            build = root / "build"
            build.mkdir()
            (build / "firmware.bin").write_bytes(b"firmware-image")
            (build / "firmware.elf").write_bytes(b"elf-image")
            output = root / "manifest.json"
            result = self.run_manifest(build, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(manifest["toolchain"]["arduino_cli"], "1.1.1")
            self.assertEqual(manifest["toolchain"]["espressif_arduino_core"], "3.0.7")
            self.assertEqual(manifest["source"]["path"], SKETCH.as_posix())
            self.assertEqual(
                [item["path"] for item in manifest["artifacts"]],
                ["firmware.bin", "firmware.elf"],
            )
            self.assertTrue(all(len(item["sha256"]) == 64 for item in manifest["artifacts"]))

    def test_manifest_is_deterministic_for_identical_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            build = root / "build"
            build.mkdir()
            (build / "firmware.bin").write_bytes(b"same-input")
            first, second = root / "first.json", root / "second.json"
            self.assertEqual(self.run_manifest(build, first).returncode, 0)
            self.assertEqual(self.run_manifest(build, second).returncode, 0)
            self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_empty_build_output_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            build = root / "build"
            build.mkdir()
            result = self.run_manifest(build, root / "manifest.json")
            self.assertEqual(result.returncode, 2)
            self.assertIn("contains no files", result.stderr)


if __name__ == "__main__":
    unittest.main()
