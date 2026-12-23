#include <cassert>
#include <cstdint>
#include <cstring>
#include <string>
#include "ia02_protocol.h"

static std::string frame(uint32_t seq, uint32_t uptime) {
  return "IA02,1,0,51.2,1,52,51.1,-0.5,12,2,3,0.2,4,0.1,1,2,3,4,5,6,7," +
         std::to_string(seq) + "," + std::to_string(uptime);
}
static bool parse(std::string s, IA02::Packet *p) {
  return IA02::parsePacket(&s[0], p);
}

static std::string v2Frame(uint32_t seq, uint32_t uptime) {
  std::string protectedText = frame(seq, uptime);
  protectedText.replace(0, 4, "IA02V2");
  const uint16_t crc = IA02::crc16CcittFalse(
      reinterpret_cast<const uint8_t *>(protectedText.data()), protectedText.size());
  static const char hex[] = "0123456789ABCDEF";
  std::string checksum;
  checksum += hex[(crc >> 12) & 0x0F];
  checksum += hex[(crc >> 8) & 0x0F];
  checksum += hex[(crc >> 4) & 0x0F];
  checksum += hex[crc & 0x0F];
  return protectedText + "," + checksum;
}
static bool parseV2(std::string s, IA02::Packet *p) {
  return IA02::parsePacketV2(&s[0], p);
}
int main() {
  // CRC-16/CCITT-FALSE published check value and corruption detection.
  const char *check = "123456789";
  assert(IA02::crc16CcittFalse(
      reinterpret_cast<const uint8_t *>(check), std::strlen(check)) == 0x29B1U);
  std::string protectedText = frame(30, 3000);
  const uint16_t originalCrc = IA02::crc16CcittFalse(
      reinterpret_cast<const uint8_t *>(protectedText.data()), protectedText.size());
  std::string oneBitFlip = protectedText;
  oneBitFlip[10] = static_cast<char>(oneBitFlip[10] ^ 0x01);
  assert(IA02::crc16CcittFalse(
      reinterpret_cast<const uint8_t *>(oneBitFlip.data()), oneBitFlip.size()) != originalCrc);
  std::string fieldCorruption = protectedText;
  fieldCorruption.replace(fieldCorruption.find("51.2"), 4, "51.3");
  assert(IA02::crc16CcittFalse(
      reinterpret_cast<const uint8_t *>(fieldCorruption.data()), fieldCorruption.size()) != originalCrc);
  assert(IA02::crc16CcittFalse(nullptr, 0) == 0xFFFFU);

  // Strict IA02 v2 parsing: exact serialized bytes are CRC protected.
  IA02::Packet v2Packet{};
  const std::string validV2 = v2Frame(40, 4000);
  assert(parseV2(validV2, &v2Packet));
  assert(v2Packet.sequence == 40 && v2Packet.senderUptime == 4000);
  assert(!parseV2(frame(40, 4000), &v2Packet)); // no implicit v1 downgrade
  assert(!parseV2("IA02V2,1,0,51.2", &v2Packet)); // truncated
  assert(!parseV2(validV2 + ",EXTRA", &v2Packet)); // extra field
  std::string badCrc = validV2;
  badCrc[badCrc.size() - 1] = badCrc.back() == '0' ? '1' : '0';
  assert(!parseV2(badCrc, &v2Packet));
  std::string changedMeasurement = validV2;
  changedMeasurement.replace(changedMeasurement.find("51.2"), 4, "51.3");
  assert(!parseV2(changedMeasurement, &v2Packet));
  std::string alphaChecksumFrame;
  for (uint32_t candidate = 1; candidate < 10000; ++candidate) {
    const std::string candidateFrame = v2Frame(candidate, 4000);
    if (candidateFrame.find_first_of("ABCDEF", candidateFrame.size() - 4) != std::string::npos) {
      alphaChecksumFrame = candidateFrame;
      break;
    }
  }
  assert(!alphaChecksumFrame.empty());
  std::string lowerChecksum = alphaChecksumFrame;
  for (size_t i = lowerChecksum.size() - 4; i < lowerChecksum.size(); ++i)
    if (lowerChecksum[i] >= 'A' && lowerChecksum[i] <= 'F')
      lowerChecksum[i] = static_cast<char>(lowerChecksum[i] - 'A' + 'a');
  assert(!parseV2(lowerChecksum, &v2Packet));
  std::string malformedChecksum = validV2;
  malformedChecksum.back() = 'G';
  assert(!parseV2(malformedChecksum, &v2Packet));
  std::string wrongPrefix = validV2;
  wrongPrefix.replace(0, 6, "IA02V1");
  assert(!parseV2(wrongPrefix, &v2Packet));
  std::string tooLongV2(IA02::kMaxLine + 1, 'A');
  assert(!parseV2(tooLongV2, &v2Packet));

  IA02::Packet p{};
  assert(parse(frame(10, 1000), &p));
  assert(p.sequence == 10 && p.senderUptime == 1000);
  assert(!parse("IA02,1,0,51.2", &p));
  assert(!parse(frame(11, 1001) + ",extra", &p));
  assert(!parse(frame(11, 1001).replace(0, 4, "BAD!"), &p));
  assert(!parse("IA02,1,0,nan,1,52,51.1,-0.5,12,2,3,0.2,4,0.1,1,2,3,4,5,6,7,11,1001", &p));
  assert(!parse("IA02,1,0,51.2,1,52,51.1,-0.5,12,2,3,0.2,4,0.1,-1,2,3,4,5,6,7,11,1001", &p));
  assert(!parse("IA02,7,0,51.2,1,52,51.1,-0.5,12,2,3,0.2,4,0.1,1,2,3,4,5,6,7,11,1001", &p));
  assert(IA02::isNewer(11, 10));
  assert(!IA02::isNewer(10, 10));
  assert(!IA02::isNewer(9, 10));
  assert(IA02::isNewer(0, UINT32_MAX));
  assert(!IA02::isNewer(UINT32_MAX, 0));
  assert(!IA02::isStale(1500, 1000, 500));
  assert(IA02::isStale(1501, 1000, 500));
  assert(IA02::isStale(5, UINT32_MAX - 100, 100)); // millis wrap

  // Stream framing: CRLF, back-to-back records and empty lines.
  IA02::LineDecoder decoder;
  const std::string valid = frame(20, 2000);
  IA02::FrameEvent event = IA02::FRAME_NONE;
  for (char ch : valid + "\r\n" + frame(21, 2100) + "\n") {
    event = decoder.push(ch);
    if (event == IA02::FRAME_READY) {
      IA02::Packet streamed{};
      assert(IA02::parsePacket(decoder.frame(), &streamed));
    }
  }
  assert(event == IA02::FRAME_READY);

  // Truncated/corrupt record must not poison the following valid frame.
  bool sawBad = false;
  for (char ch : std::string("IA02,1,0,51.2\n") + frame(22, 2200) + "\n") {
    event = decoder.push(ch);
    if (event == IA02::FRAME_READY) {
      IA02::Packet streamed{};
      if (!IA02::parsePacket(decoder.frame(), &streamed)) sawBad = true;
      else assert(streamed.sequence == 22);
    }
  }
  assert(sawBad);

  // Oversize frame is dropped once, through newline, then decoder recovers.
  std::string huge(IA02::kMaxLine + 40, 'X');
  huge += "\n" + frame(23, 2300) + "\n";
  unsigned drops = 0;
  unsigned ready = 0;
  for (char ch : huge) {
    event = decoder.push(ch);
    if (event == IA02::FRAME_DROPPED) ++drops;
    if (event == IA02::FRAME_READY) {
      ++ready;
      IA02::Packet streamed{};
      assert(IA02::parsePacket(decoder.frame(), &streamed));
      assert(streamed.sequence == 23);
    }
  }
  assert(drops == 1 && ready == 1);

  // Deterministic byte-noise fuzz: bounded decoder must remain recoverable.
  uint32_t rng = 0x12345678;
  for (unsigned i = 0; i < 20000; ++i) {
    rng = rng * 1664525UL + 1013904223UL;
    const char noise = (i % 97 == 96) ? '\n' : static_cast<char>(rng >> 24);
    decoder.push(noise);
  }
  decoder.push('\n'); // terminate any residual noise fragment
  for (char ch : frame(24, 2400) + "\n") event = decoder.push(ch);
  assert(event == IA02::FRAME_READY);
  IA02::Packet recovered{};
  assert(IA02::parsePacket(decoder.frame(), &recovered));
  assert(recovered.sequence == 24);

  // Exact fixed-buffer boundaries: 240 bytes accepted, 241st byte rejected.
  IA02::LineDecoder boundary239;
  event = IA02::FRAME_NONE;
  for (unsigned i = 0; i < 239; ++i) event = boundary239.push('A');
  assert(event == IA02::FRAME_NONE);
  assert(boundary239.push('\n') == IA02::FRAME_READY);

  IA02::LineDecoder boundary240;
  for (unsigned i = 0; i < 240; ++i) event = boundary240.push('B');
  assert(event == IA02::FRAME_NONE);
  assert(boundary240.push('\n') == IA02::FRAME_READY);

  IA02::LineDecoder boundary241;
  unsigned boundaryDrops = 0;
  for (unsigned i = 0; i < 241; ++i)
    if (boundary241.push('C') == IA02::FRAME_DROPPED) ++boundaryDrops;
  assert(boundaryDrops == 1);
  assert(boundary241.push('\n') == IA02::FRAME_NONE);
  assert(boundary241.push('\n') == IA02::FRAME_NONE); // empty delimiters
  assert(boundary241.push('Z') == IA02::FRAME_NONE);
  assert(boundary241.push('\n') == IA02::FRAME_READY);

  // Repeated oversized frames each produce one drop and recover independently.
  IA02::LineDecoder repeated;
  unsigned repeatedDrops = 0;
  for (unsigned n = 0; n < 3; ++n) {
    for (unsigned i = 0; i < IA02::kMaxLine + 2; ++i)
      if (repeated.push('Q') == IA02::FRAME_DROPPED) ++repeatedDrops;
    assert(repeated.push('\n') == IA02::FRAME_NONE);
  }
  assert(repeatedDrops == 3);
  return 0;
}