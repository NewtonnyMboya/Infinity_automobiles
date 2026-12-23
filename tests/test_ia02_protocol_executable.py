from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ExecutableProtocolTests(unittest.TestCase):
    def test_shared_cpp_parser_and_sequence_logic(self):
        with tempfile.TemporaryDirectory(prefix="ia02-protocol-") as tmp:
            binary = Path(tmp) / "ia02_protocol_test"
            source = ROOT / "tests" / "ia02_protocol_host_test.cpp"
            header_dir = ROOT / "firmware" / "esp32" / "telemetry"
            subprocess.run(
                ["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                 "-I", str(header_dir), str(source), "-o", str(binary)],
                check=True, capture_output=True, text=True,
            )
            subprocess.run([str(binary)], check=True, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()