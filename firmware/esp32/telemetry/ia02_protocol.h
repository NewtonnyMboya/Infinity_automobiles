#pragma once
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>

namespace IA02 {
static const uint8_t kPayloadFields = 22;
static const size_t kMaxLine = 240;

// CRC-16/CCITT-FALSE: poly=0x1021, init=0xFFFF, refin=false,
// refout=false, xorout=0x0000. Used by the proposed IA02 v2 envelope.
// The input is the exact serialized ASCII byte sequence, not parsed values.
inline uint16_t crc16CcittFalse(const uint8_t *data, size_t length) {
  uint16_t crc = 0xFFFF;
  if (!data && length != 0) return 0;
  for (size_t i = 0; i < length; ++i) {
    crc ^= static_cast<uint16_t>(data[i]) << 8;
    for (uint8_t bit = 0; bit < 8; ++bit) {
      crc = (crc & 0x8000U)
                ? static_cast<uint16_t>((crc << 1) ^ 0x1021U)
                : static_cast<uint16_t>(crc << 1);
    }
  }
  return crc;
}

struct Packet {
  double values[kPayloadFields];
  uint32_t sequence;
  uint32_t senderUptime;
};

enum FrameEvent { FRAME_NONE, FRAME_READY, FRAME_DROPPED };

class LineDecoder {
 public:
  LineDecoder() : length_(0), discarding_(false) { buffer_[0] = '\0'; }

  FrameEvent push(char c) {
    if (c == '\n') {
      if (discarding_) {
        discarding_ = false;
        length_ = 0;
        buffer_[0] = '\0';
        return FRAME_NONE;
      }
      if (length_ == 0) return FRAME_NONE;
      buffer_[length_] = '\0';
      length_ = 0;
      return FRAME_READY;
    }
    if (c == '\r' || discarding_) return FRAME_NONE;
    if (length_ < kMaxLine) {
      buffer_[length_++] = c;
      return FRAME_NONE;
    }
    discarding_ = true;
    length_ = 0;
    buffer_[0] = '\0';
    return FRAME_DROPPED;
  }

  char *frame() { return buffer_; }

 private:
  char buffer_[kMaxLine + 1];
  size_t length_;
  bool discarding_;
};

inline bool parseFinite(const char *token, double *out) {
  if (!token || !*token) return false;
  char *end = nullptr;
  const double value = std::strtod(token, &end);
  if (end == token || *end != '\0' || !std::isfinite(value)) return false;
  *out = value;
  return true;
}

inline bool parsePacket(char *line, Packet *packet);


inline int crcHexNibble(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  return -1; // v2 checksum encoding is uppercase hexadecimal only
}

// Strict IA02 v2 envelope parser. CRC covers exact ASCII bytes from the
// 'I' in IA02V2 through the final numeric field, excluding the comma and
// four checksum characters. The v1 parser and wire format remain unchanged.
inline bool parsePacketV2(char *line, Packet *packet) {
  if (!line || !packet || std::strncmp(line, "IA02V2,", 7) != 0) return false;
  const size_t length = std::strlen(line);
  if (length == 0 || length > kMaxLine) return false;

  char *checksumSeparator = std::strrchr(line, ',');
  if (!checksumSeparator || std::strlen(checksumSeparator + 1) != 4) return false;
  uint16_t supplied = 0;
  for (uint8_t i = 0; i < 4; ++i) {
    const int nibble = crcHexNibble(checksumSeparator[1 + i]);
    if (nibble < 0) return false;
    supplied = static_cast<uint16_t>((supplied << 4) | nibble);
  }

  const size_t coveredLength = static_cast<size_t>(checksumSeparator - line);
  const uint16_t calculated = crc16CcittFalse(
      reinterpret_cast<const uint8_t *>(line), coveredLength);
  if (calculated != supplied) return false;

  // Reuse the exact v1 numeric validator after translating only the prefix.
  // This prevents the v1 and v2 field/range rules from drifting apart.
  const size_t payloadLength = static_cast<size_t>(checksumSeparator - (line + 7));
  char legacy[kMaxLine + 1];
  if (5 + payloadLength >= sizeof(legacy)) return false;
  std::memcpy(legacy, "IA02,", 5);
  std::memcpy(legacy + 5, line + 7, payloadLength);
  legacy[5 + payloadLength] = '\\0';
  return parsePacket(legacy, packet);
}

inline bool parsePacket(char *line, Packet *packet) {
  if (!line || !packet || std::strncmp(line, "IA02,", 5) != 0) return false;
  char *cursor = line + 5;
  for (uint8_t i = 0; i < kPayloadFields; ++i) {
    char *comma = std::strchr(cursor, ',');
    if (i < kPayloadFields - 1) {
      if (!comma) return false;
      *comma = '\0';
    } else if (comma) {
      return false;
    }
    if (!parseFinite(cursor, &packet->values[i])) return false;
    cursor = comma ? comma + 1 : cursor + std::strlen(cursor);
  }

  const double *v = packet->values;
  if (v[0] < 0 || v[0] > 6 || std::floor(v[0]) != v[0]) return false;
  if (v[1] < 0 || v[1] > 11 || std::floor(v[1]) != v[1]) return false;

  const double upper[] = {70, 150, 70, 70, 150, 100, 100, 30, 100, 30, 100};
  for (uint8_t i = 0; i < 11; ++i) {
    const double value = v[i + 2];
    if (value > upper[i]) return false;
    if ((i == 0 || i == 2 || i == 3 || i == 5 || i == 7 || i == 9) && value < 0)
      return false;
  }
  for (uint8_t i = 13; i < 20; ++i) if (v[i] < 0) return false;

  for (uint8_t i = 20; i < 22; ++i) {
    if (v[i] < 0 || v[i] > 4294967295.0 || std::floor(v[i]) != v[i])
      return false;
  }
  packet->sequence = static_cast<uint32_t>(v[20]);
  packet->senderUptime = static_cast<uint32_t>(v[21]);
  return true;
}

inline bool isNewer(uint32_t candidate, uint32_t previous) {
  return static_cast<int32_t>(candidate - previous) > 0;
}

inline bool isStale(uint32_t now, uint32_t lastReceive, uint32_t timeout) {
  return static_cast<uint32_t>(now - lastReceive) > timeout;
}
} // namespace IA02