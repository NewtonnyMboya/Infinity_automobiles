/*
 * INFINITY AUTOMOBILES — IA-03.3 telemetry receiver
 * ESP32 UART2 receiver. Monitoring only; never a safety controller.
 * IA02 v1 CSV: prefix + 20 values/counters + sequence + sender uptime.
 *
 * Electrical interface: isolated UART or suitable 5V-to-3.3V
 * level translation. Never connect Mega 5V TX directly to ESP32 RX.
 * GPIO16/17 remain provisional until exact module/carrier review.
 */
#include <Arduino.h>
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
#include "ia02_protocol.h"

static const int UART_RX_PIN = 16;
static const int UART_TX_PIN = 17;
static const uint32_t UART_BAUD = 115200;
static const uint32_t TELEMETRY_STALE_MS = 1000UL;

HardwareSerial VehicleLink(2);
IA02::LineDecoder lineDecoder;
uint32_t validPackets = 0;
uint32_t invalidPackets = 0;
uint32_t lastSequence = 0;
uint32_t lastSenderUptime = 0;
uint32_t lastValidReceiveMs = 0;
bool haveSequence = false;
bool haveValidPacket = false;
bool staleReported = false;

bool validatePacket(char *line, uint32_t *sequence, uint32_t *senderUptime) {
  IA02::Packet packet;
  if (!IA02::parsePacket(line, &packet)) return false;

  // Signed modular comparison supports uint32 millis/sequence wrap.
  if (haveSequence) {
    if (!IA02::isNewer(packet.sequence, lastSequence)) return false;
    if (!IA02::isNewer(packet.senderUptime, lastSenderUptime)) return false;
  }
  *sequence = packet.sequence;
  *senderUptime = packet.senderUptime;
  return true;
}

void processPacket(char *line) {
  uint32_t sequence = 0;
  uint32_t senderUptime = 0;
  if (!validatePacket(line, &sequence, &senderUptime)) {
    ++invalidPackets;
    Serial.println("INVALID IA02 v1 telemetry packet");
    return;
  }

  lastSequence = sequence;
  lastSenderUptime = senderUptime;
  haveSequence = true;
  haveValidPacket = true;
  staleReported = false;
  lastValidReceiveMs = millis();
  ++validPackets;

  Serial.print("DATA,");
  Serial.println(line);
  Serial.print("VALID_PACKETS=");
  Serial.print(validPackets);
  Serial.print(",INVALID_PACKETS=");
  Serial.println(invalidPackets);
}

void reportStaleTelemetry() {
  if (haveValidPacket && !staleReported &&
      IA02::isStale(millis(), lastValidReceiveMs, TELEMETRY_STALE_MS)) {
    staleReported = true;
    Serial.println("STALE IA02 telemetry: sender link timeout");
  }
}

void setup() {
  Serial.begin(115200);
  VehicleLink.begin(UART_BAUD, SERIAL_8N1, UART_RX_PIN, UART_TX_PIN);
  Serial.println("INFINITY AUTOMOBILES IA-03.3 TELEMETRY");
  Serial.println("Monitoring-only interface active; IA02 schema v1");
}

void loop() {
  while (VehicleLink.available()) {
    const char c = (char)VehicleLink.read();
    const IA02::FrameEvent event = lineDecoder.push(c);
    if (event == IA02::FRAME_READY) {
      processPacket(lineDecoder.frame());
    } else if (event == IA02::FRAME_DROPPED) {
      ++invalidPackets;
      Serial.println("OVERSIZE IA02 frame discarded");
    }
  }
  reportStaleTelemetry();
}