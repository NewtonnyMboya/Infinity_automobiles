# IA-03 Firmware Toolchain and Build Evidence

Date: 2026-12-23

## AVR toolchain installed

Installed Debian packages in the connected Debian 13 PRoot environment:
- gcc-avr 14.2.0
- avr-libc 2.2.1
- arduino-builder 1.3.25
- arduino-core-avr 1.8.7
- arduino-ctags

## Arduino Mega 2560 translation-unit compile

Command:

    cd /root/Infinity_Automobiles
    avr-g++ -c -x c++ -std=gnu++11 -Os -Wall -Wextra -fno-exceptions -ffunction-sections -fdata-sections -mmcu=atmega2560 -DF_CPU=16000000UL -DARDUINO=10819 -DARDUINO_AVR_MEGA2560 -DARDUINO_ARCH_AVR -I/usr/share/arduino/hardware/arduino/avr/cores/arduino -I/usr/share/arduino/hardware/arduino/avr/variants/mega -o /tmp/ia03-mega-supervisor.o firmware/arduino-mega/ia_supervisor/ia_supervisor.ino

Result: PASS. The supervisor source compiled into an AVR relocatable object.
- Object format: ELF 32-bit LSB relocatable, Atmel AVR 8-bit.
- Object section sizes: text 4504 bytes, data 0 bytes, bss 95 bytes.

## Scope and limitations

This is a translation-unit compile, not a complete Arduino firmware build:
- Arduino core linking and final ELF/HEX generation were not performed.
- The arduino-builder attempt did not complete because Debian's packaged tool layout did not satisfy its ctags discovery.
- ESP32 firmware has not been compiled; no ESP32 board package/toolchain is installed.
- No board upload, serial validation, hardware-in-loop test, calibration, battery or motor energization occurred.
- Compile success does not validate electrical safety, timing under real loads, pin mapping, sensor scaling or independent hardware protections.

## Next build actions

1. Resolve Arduino Builder's ctags/tool discovery or create a reproducible direct core-link build.
2. Obtain/install an ESP32 Arduino/PlatformIO toolchain compatible with the selected ESP32 board.
3. Compile both firmware targets from clean build directories and preserve complete logs.
4. Add HIL tests for open-wire, stuck contactor, pre-charge timeout, watchdog reset, stale sensor, BMS fault and E-stop.


## IA-03.1 complete Arduino Mega sketch build — 2026-12-23

A complete Arduino Builder build succeeded for Arduino Mega 2560 (ATmega2560), not merely a translation-unit compile.

Command:
```sh
arduino-builder -compile \
  -hardware /usr/share/arduino/hardware \
  -tools /usr/share/arduino-builder \
  -fqbn arduino:avr:mega:cpu=atmega2560 \
  -build-path /tmp/ia03-arduino-build \
  -warnings all \
  -prefs 'tools.ctags.path=/usr/bin' \
  -prefs 'tools.ctags.cmd.path=arduino-ctags' \
  -prefs 'tools.ctags.pattern="{cmd.path}" -u --language-force=c++ -f - --c++-kinds=svpf --fields=KSTtzns --line-directives "{source_file}"' \
  /root/Infinity_Automobiles/firmware/arduino-mega/ia_supervisor/ia_supervisor.ino
```

Result: exit code 0. Builder reported:
- Program storage: 8,344 bytes / 253,952 bytes (3%).
- Global variables: 452 bytes / 8,192 bytes (5%).
- Artifacts created: `ia_supervisor.ino.elf` (174,772 bytes), `ia_supervisor.ino.hex` (23,500 bytes), and `ia_supervisor.ino.with_bootloader.hex` (39,608 bytes).
- Four warnings were emitted from Arduino core `new.cpp` for unused `tag` parameters; no sketch compile error was reported.

Artifact directory: `/tmp/ia03-arduino-build` (build evidence only; artifacts are not committed to the project).

This confirms a complete compile/link and HEX generation for the Arduino Mega sketch. It does not confirm upload, runtime behavior, HIL, electrical safety, or calibration. ESP32 build remains unavailable because no Arduino CLI, PlatformIO, or ESP32 compiler was found on this workstation.


## IA-03.3 transmitter rebuild — 2026-12-23

The Arduino Mega transmitter was updated to emit the frozen IA02 v1 schema: the original 20 payload measurements/counters plus packet sequence and sender uptime, in addition to the literal `IA02` prefix. A clean Arduino Mega 2560 build completed successfully after this transmitter change.

Build command (create the build directory first):
```sh
mkdir -p /tmp/ia033-arduino-build
arduino-builder -compile -hardware /usr/share/arduino/hardware -tools /usr/share/arduino-builder -fqbn arduino:avr:mega:cpu=atmega2560 -build-path /tmp/ia033-arduino-build -warnings all -prefs 'tools.ctags.path=/usr/bin' -prefs 'tools.ctags.cmd.path=arduino-ctags' -prefs 'tools.ctags.pattern="{cmd.path}" -u --language-force=c++ -f - --c++-kinds=svpf --fields=KSTtzns --line-directives "{source_file}"' /root/Infinity_Automobiles/firmware/arduino-mega/ia_supervisor/ia_supervisor.ino
```

Result: exit code 0. Builder reported 8,438 bytes program storage (3%) and 456 bytes global variables (5%). `avr-size` reports text 8,438, data 0, bss 422. HEX SHA-256: `64b4dd777ce0687afae28a1ac1cf25bc16dbecd894bb61b6616e385a21e5710a`. Artifact directory: `/tmp/ia033-arduino-build`.

This is a complete Mega compile/link and HEX generation, not a physical upload or runtime test. ESP32 build remains blocked on exact board/module identification and matching toolchain.
