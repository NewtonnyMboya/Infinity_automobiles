from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
RX = (ROOT / "firmware/esp32/telemetry/telemetry.ino").read_text(encoding="utf-8")
TX = (ROOT / "firmware/arduino-mega/ia_supervisor/ia_supervisor.ino").read_text(encoding="utf-8")
HEADER = (ROOT / "firmware/esp32/telemetry/ia02_protocol.h").read_text(encoding="utf-8")


class Esp32TelemetryInvariantTests(unittest.TestCase):
    def test_receiver_is_monitoring_only(self):
        self.assertIn("Monitoring only", RX)
        self.assertNotIn("digitalWrite(", RX)

    def test_stream_decoder_discards_oversize_until_newline(self):
        self.assertIn("class LineDecoder", HEADER)
        self.assertIn("discarding_", HEADER)
        self.assertIn("FRAME_DROPPED", RX)
        self.assertIn("OVERSIZE IA02 frame discarded", RX)

    def test_stream_decoder_has_fixed_bounded_buffer(self):
        self.assertIn("kMaxLine = 240", HEADER)
        self.assertIn("char buffer_[kMaxLine + 1]", HEADER)

    def test_schema_has_prefix_and_22_payload_fields(self):
        self.assertIn("kPayloadFields = 22", HEADER)
        self.assertIn('std::strncmp(line, "IA02,", 5)', HEADER)

    def test_transmitter_appends_sequence_and_uptime(self):
        self.assertIn("telemetrySequence++", TX)
        self.assertIn("Serial1.println(millis());", TX)

    def test_numeric_validation_rejects_nonfinite_and_trailing_data(self):
        self.assertIn("std::isfinite(value)", HEADER)
        self.assertIn("std::strtod(token, &end)", HEADER)
        self.assertIn("else if (comma)", HEADER)

    def test_state_fault_voltage_and_energy_ranges_are_checked(self):
        self.assertIn("v[0] > 6", HEADER)
        self.assertIn("v[1] > 11", HEADER)
        self.assertIn("v[i] < 0", HEADER)

    def test_sequence_sender_uptime_and_stale_timeout_are_checked(self):
        self.assertIn("lastSequence", RX)
        self.assertIn("lastSenderUptime", RX)
        self.assertIn("TELEMETRY_STALE_MS = 1000UL", RX)
        self.assertIn("reportStaleTelemetry()", RX)

    def test_voltage_channels_reject_negative_values(self):
        self.assertIn("value < 0", HEADER)

    def test_uart_voltage_translation_warning_is_present(self):
        self.assertIn("Never connect Mega 5V TX directly", RX)

    def test_board_pin_mapping_is_marked_provisional(self):
        self.assertIn("GPIO16/17 remain provisional", RX)


if __name__ == "__main__":
    unittest.main()