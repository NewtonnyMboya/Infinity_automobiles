/*
 * INFINITY AUTOMOBILES — IA-02
 * Arduino Mega 2560 laboratory safety supervisor.
 *
 * RELEASE LIMITATIONS:
 * - Supervisory / measurement prototype only.
 * - Motor-enable outputs remain LOW in every state.
 * - No throttle, commutation or vehicle motion control.
 * - Hardware safety relay and BMS protections are mandatory.
 * - Analog calibration constants below are placeholders.
 * - Do not connect to a live traction battery until the
 *   interface circuits, polarity, limits and firmware have
 *   been independently reviewed and bench-verified.
 *
 * External interface convention:
 * Digital safety inputs are HIGH only when the corresponding
 * isolated interface positively reports HEALTHY/CLOSED.
 * External biasing must make an open wire read LOW.
 * All power-driver inputs require hardware pull-downs so
 * outputs default OFF during reset or MCU power loss.
 */

#include <Arduino.h>
#include <avr/wdt.h>
#include <math.h>

// ---------------- Digital inputs ----------------
const uint8_t PIN_ESTOP_HEALTHY = 22;
const uint8_t PIN_BMS_A_HEALTHY = 23;
const uint8_t PIN_BMS_B_HEALTHY = 24;
const uint8_t PIN_DRIVE_FAULT_N = 25; // HIGH = no fault
const uint8_t PIN_CONTACTOR_FB  = 26; // HIGH = contactor closed
const uint8_t PIN_SAFETY_RELAY  = 27; // HIGH = safety relay healthy
const uint8_t PIN_ARM_SWITCH    = 36; // HIGH = operator request

// ---------------- Digital outputs ----------------
const uint8_t PIN_PRECHARGE_CMD = 30;
const uint8_t PIN_CONTACTOR_CMD = 31;
const uint8_t MOTOR_ENABLE[4] = {32, 33, 34, 35};

// ---------------- Analog inputs ----------------
// These are conditioned, isolated sensor outputs only.
// Never connect battery or motor phase voltage directly.
const uint8_t PIN_BAT_A_V = A0;
const uint8_t PIN_BAT_A_I = A1;
const uint8_t PIN_BUS_V   = A2;
const uint8_t PIN_BAT_B_V = A3;
const uint8_t PIN_BAT_B_I = A4;
const uint8_t PIN_DYN_V   = A5;
const uint8_t PIN_DYN_I   = A6;
const uint8_t PIN_TEG_V   = A7;
const uint8_t PIN_TEG_I   = A8;
const uint8_t PIN_PIEZO_V = A9;
const uint8_t PIN_PIEZO_I = A10;

// ---------------- ADC and calibration ----------------
const float ADC_REF_V = 5.000f;
const float ADC_MAX = 1023.0f;

// PLACEHOLDER ONLY. Replace each value from calibration records.
const float BAT_A_V_GAIN = 20.0f;
const float BUS_V_GAIN   = 20.0f;
const float BAT_B_V_GAIN = 20.0f;
const float DYN_V_GAIN   = 20.0f;
const float TEG_V_GAIN   = 5.0f;
const float PIEZO_V_GAIN = 5.0f;

const float BAT_A_I_ZERO_V = 2.500f;
const float BAT_B_I_ZERO_V = 2.500f;
const float DYN_I_ZERO_V   = 2.500f;
const float TEG_I_ZERO_V   = 2.500f;
const float PIEZO_I_ZERO_V = 2.500f;

const float BAT_A_I_GAIN = 20.0f; // A per sensor volt from zero
const float BAT_B_I_GAIN = 20.0f;
const float DYN_I_GAIN   = 10.0f;
const float TEG_I_GAIN   = 1.0f;
const float PIEZO_I_GAIN = 1.0f;

// ---------------- Prototype limits ----------------
// These are conservative software guards, not BMS settings.
const float BATTERY_MIN_V = 40.0f;
const float BATTERY_MAX_V = 58.4f;
const float BAT_A_MAX_DISCHARGE_A = 60.0f;
const float BAT_A_MAX_CHARGE_A = 5.0f;
const float BAT_B_MAX_CHARGE_A = 5.0f;

// Pre-charge acceptance must be validated against measured
// DC-link capacitance, resistor pulse rating and contactor.
const float PRECHARGE_RATIO = 0.90f;
const unsigned long PRECHARGE_TIMEOUT_MS = 5000UL;
const unsigned long PRECHARGE_STABLE_MS = 500UL;
const unsigned long CONTACTOR_FEEDBACK_TIMEOUT_MS = 500UL;

const unsigned long SELF_TEST_MS = 1000UL;
const unsigned long TELEMETRY_INTERVAL_MS = 250UL;
const unsigned long MAX_ENERGY_SAMPLE_GAP_MS = 1000UL;

// ---------------- States and faults ----------------
enum State : uint8_t {
  ST_OFF = 0,
  ST_SELF_TEST = 1,
  ST_PRECHARGE = 2,
  ST_CONTACTOR_VERIFY = 3,
  ST_READY = 4,
  ST_OPEN_VERIFY = 5,
  ST_FAULT = 6
};

enum Fault : uint8_t {
  F_NONE = 0,
  F_ESTOP = 1,
  F_BMS_A = 2,
  F_BMS_B = 3,
  F_DRIVE = 4,
  F_SAFETY_RELAY = 5,
  F_BATTERY_VOLTAGE = 6,
  F_CURRENT_LIMIT = 7,
  F_SENSOR_RANGE = 8,
  F_PRECHARGE_TIMEOUT = 9,
  F_CONTACTOR_FEEDBACK = 10,
  F_UNEXPECTED_CONTACTOR = 11
};

State state = ST_OFF;
Fault fault = F_NONE;
bool faultLatched = false;

unsigned long stateSince = 0;
unsigned long prechargeStableSince = 0;
unsigned long contactorRequestSince = 0;
unsigned long lastTelemetry = 0;
unsigned long lastEnergySample = 0;

// ---------------- Measurements ----------------
float batAV = 0, batAA = 0, busV = 0;
float batBV = 0, batBA = 0, dynV = 0, dynA = 0;
float tegV = 0, tegA = 0, piezoV = 0, piezoA = 0;

// Signed battery energy: positive current = discharge,
// negative current = charging.
double batADischargeWh = 0, batAChargeWh = 0;
double batBDischargeWh = 0, batBChargeWh = 0;
double dynamoOutputWh = 0, tegOutputWh = 0, piezoOutputWh = 0;
uint32_t telemetrySequence = 0;

float adcVolts(uint8_t pin) {
  uint32_t sum = 0;
  for (uint8_t i = 0; i < 16; ++i) sum += analogRead(pin);
  return (sum / 16.0f) * ADC_REF_V / ADC_MAX;
}

float scaledVoltage(uint8_t pin, float gain) {
  return adcVolts(pin) * gain;
}

float scaledCurrent(uint8_t pin, float zeroV, float ampsPerVolt) {
  return (adcVolts(pin) - zeroV) * ampsPerVolt;
}

void readSensors() {
  batAV = scaledVoltage(PIN_BAT_A_V, BAT_A_V_GAIN);
  batAA = scaledCurrent(PIN_BAT_A_I, BAT_A_I_ZERO_V, BAT_A_I_GAIN);
  busV  = scaledVoltage(PIN_BUS_V, BUS_V_GAIN);

  batBV = scaledVoltage(PIN_BAT_B_V, BAT_B_V_GAIN);
  batBA = scaledCurrent(PIN_BAT_B_I, BAT_B_I_ZERO_V, BAT_B_I_GAIN);

  dynV = scaledVoltage(PIN_DYN_V, DYN_V_GAIN);
  dynA = scaledCurrent(PIN_DYN_I, DYN_I_ZERO_V, DYN_I_GAIN);

  tegV = scaledVoltage(PIN_TEG_V, TEG_V_GAIN);
  tegA = scaledCurrent(PIN_TEG_I, TEG_I_ZERO_V, TEG_I_GAIN);

  piezoV = scaledVoltage(PIN_PIEZO_V, PIEZO_V_GAIN);
  piezoA = scaledCurrent(PIN_PIEZO_I, PIEZO_I_ZERO_V, PIEZO_I_GAIN);
}

bool allSafetyInputsHealthy() {
  return digitalRead(PIN_ESTOP_HEALTHY) == HIGH &&
         digitalRead(PIN_BMS_A_HEALTHY) == HIGH &&
         digitalRead(PIN_BMS_B_HEALTHY) == HIGH &&
         digitalRead(PIN_DRIVE_FAULT_N) == HIGH &&
         digitalRead(PIN_SAFETY_RELAY) == HIGH;
}

void allMotorEnablesOff() {
  for (uint8_t i = 0; i < 4; ++i) digitalWrite(MOTOR_ENABLE[i], LOW);
}

void powerRequestsOff() {
  allMotorEnablesOff();
  digitalWrite(PIN_PRECHARGE_CMD, LOW);
  digitalWrite(PIN_CONTACTOR_CMD, LOW);
}

void latchFault(Fault f) {
  if (!faultLatched) {
    fault = f;
    faultLatched = true;
  }
  state = ST_FAULT;
  powerRequestsOff();
}

bool sensorValuesPlausible() {
  const float values[] = {
    batAV, batAA, busV, batBV, batBA,
    dynV, dynA, tegV, tegA, piezoV, piezoA
  };
  for (uint8_t i = 0; i < sizeof(values) / sizeof(values[0]); ++i) {
    if (!isfinite(values[i])) return false;
  }

  // Voltage channels must be non-negative and within conditioned ranges.
  if (batAV < 0 || batAV > 70 || busV < 0 || busV > 70 ||
      batBV < 0 || batBV > 70 || dynV < 0 || dynV > 100 ||
      tegV < 0 || tegV > 30 || piezoV < 0 || piezoV > 30) {
    return false;
  }
  return true;
}

bool checkSafety() {
  if (digitalRead(PIN_ESTOP_HEALTHY) != HIGH) {
    latchFault(F_ESTOP); return false;
  }
  if (digitalRead(PIN_BMS_A_HEALTHY) != HIGH) {
    latchFault(F_BMS_A); return false;
  }
  if (digitalRead(PIN_BMS_B_HEALTHY) != HIGH) {
    latchFault(F_BMS_B); return false;
  }
  if (digitalRead(PIN_DRIVE_FAULT_N) != HIGH) {
    latchFault(F_DRIVE); return false;
  }
  if (digitalRead(PIN_SAFETY_RELAY) != HIGH) {
    latchFault(F_SAFETY_RELAY); return false;
  }
  if (!sensorValuesPlausible()) {
    latchFault(F_SENSOR_RANGE); return false;
  }

  if (batAV < BATTERY_MIN_V || batAV > BATTERY_MAX_V ||
      batBV < BATTERY_MIN_V || batBV > BATTERY_MAX_V) {
    latchFault(F_BATTERY_VOLTAGE); return false;
  }
  if (batAA > BAT_A_MAX_DISCHARGE_A ||
      batAA < -BAT_A_MAX_CHARGE_A ||
      batBA < -BAT_B_MAX_CHARGE_A) {
    latchFault(F_CURRENT_LIMIT); return false;
  }
  return true;
}

void integrateEnergy(unsigned long now) {
  if (lastEnergySample == 0) {
    lastEnergySample = now;
    return;
  }

  const unsigned long elapsedMs = now - lastEnergySample;
  lastEnergySample = now;

  // Do not integrate over a long scheduling gap; report/log it.
  if (elapsedMs == 0 || elapsedMs > MAX_ENERGY_SAMPLE_GAP_MS) return;

  const double dtHours = elapsedMs / 3600000.0;

  const double batAPower = (double)batAV * batAA;
  const double batBPower = (double)batBV * batBA;
  const double dynPower = (double)dynV * dynA;
  const double tegPower = (double)tegV * tegA;
  const double piezoPower = (double)piezoV * piezoA;

  if (batAPower > 0) batADischargeWh += batAPower * dtHours;
  else batAChargeWh += (-batAPower) * dtHours;

  if (batBPower > 0) batBDischargeWh += batBPower * dtHours;
  else batBChargeWh += (-batBPower) * dtHours;

  if (dynPower > 0) dynamoOutputWh += dynPower * dtHours;
  if (tegPower > 0) tegOutputWh += tegPower * dtHours;
  if (piezoPower > 0) piezoOutputWh += piezoPower * dtHours;
}

void sendTelemetry() {
  Serial1.print(F("IA02,"));
  Serial1.print((uint8_t)state); Serial1.print(',');
  Serial1.print((uint8_t)fault); Serial1.print(',');
  Serial1.print(batAV, 3); Serial1.print(',');
  Serial1.print(batAA, 3); Serial1.print(',');
  Serial1.print(busV, 3); Serial1.print(',');
  Serial1.print(batBV, 3); Serial1.print(',');
  Serial1.print(batBA, 3); Serial1.print(',');
  Serial1.print(dynV, 3); Serial1.print(',');
  Serial1.print(dynA, 3); Serial1.print(',');
  Serial1.print(tegV, 3); Serial1.print(',');
  Serial1.print(tegA, 3); Serial1.print(',');
  Serial1.print(piezoV, 3); Serial1.print(',');
  Serial1.print(piezoA, 3); Serial1.print(',');
  Serial1.print(batADischargeWh, 5); Serial1.print(',');
  Serial1.print(batAChargeWh, 5); Serial1.print(',');
  Serial1.print(batBDischargeWh, 5); Serial1.print(',');
  Serial1.print(batBChargeWh, 5); Serial1.print(',');
  Serial1.print(dynamoOutputWh, 5); Serial1.print(',');
  Serial1.print(tegOutputWh, 5); Serial1.print(',');
  Serial1.print(piezoOutputWh, 5); Serial1.print(',');
  Serial1.print(telemetrySequence++); Serial1.print(',');
  Serial1.println(millis());
}

void setState(State next) {
  state = next;
  stateSince = millis();
}

void setup() {
  // Preload output latches LOW before setting OUTPUT mode.
  digitalWrite(PIN_PRECHARGE_CMD, LOW);
  digitalWrite(PIN_CONTACTOR_CMD, LOW);
  for (uint8_t i = 0; i < 4; ++i) digitalWrite(MOTOR_ENABLE[i], LOW);

  pinMode(PIN_PRECHARGE_CMD, OUTPUT);
  pinMode(PIN_CONTACTOR_CMD, OUTPUT);
  for (uint8_t i = 0; i < 4; ++i) pinMode(MOTOR_ENABLE[i], OUTPUT);

  // External fail-safe biasing is required for these inputs.
  pinMode(PIN_ESTOP_HEALTHY, INPUT);
  pinMode(PIN_BMS_A_HEALTHY, INPUT);
  pinMode(PIN_BMS_B_HEALTHY, INPUT);
  pinMode(PIN_DRIVE_FAULT_N, INPUT);
  pinMode(PIN_CONTACTOR_FB, INPUT);
  pinMode(PIN_SAFETY_RELAY, INPUT);
  pinMode(PIN_ARM_SWITCH, INPUT);

  Serial.begin(115200);
  Serial1.begin(115200);

  powerRequestsOff();
  setState(ST_OFF);

  // If watchdog resets the MCU, external driver pull-downs and
  // the independent safety relay must leave all power outputs OFF.
  wdt_enable(WDTO_1S);
}

void loop() {
  wdt_reset();

  const unsigned long now = millis();
  readSensors();
  integrateEnergy(now);

  if (!faultLatched && state != ST_OFF) checkSafety();

  // Unexpected welded/closed contactor feedback while OFF is a fault.
  if (state == ST_OFF && digitalRead(PIN_CONTACTOR_FB) == HIGH) {
    latchFault(F_UNEXPECTED_CONTACTOR);
  }

  if (faultLatched) {
    powerRequestsOff();
    state = ST_FAULT;
  } else {
    switch (state) {
      case ST_OFF:
        powerRequestsOff();
        if (digitalRead(PIN_ARM_SWITCH) == HIGH && checkSafety()) {
          setState(ST_SELF_TEST);
        }
        break;

      case ST_SELF_TEST:
        powerRequestsOff();
        if (digitalRead(PIN_ARM_SWITCH) != HIGH) {
          setState(ST_OFF);
        } else if (now - stateSince >= SELF_TEST_MS && checkSafety()) {
          prechargeStableSince = 0;
          setState(ST_PRECHARGE);
        }
        break;

      case ST_PRECHARGE: {
        allMotorEnablesOff();
        digitalWrite(PIN_PRECHARGE_CMD, HIGH);

        if (digitalRead(PIN_ARM_SWITCH) != HIGH) {
          powerRequestsOff();
          setState(ST_OFF);
          break;
        }
        if (now - stateSince > PRECHARGE_TIMEOUT_MS) {
          latchFault(F_PRECHARGE_TIMEOUT);
          break;
        }

        const float threshold = batAV * PRECHARGE_RATIO;
        if (busV >= threshold && busV > 1.0f) {
          if (prechargeStableSince == 0) prechargeStableSince = now;
          if (now - prechargeStableSince >= PRECHARGE_STABLE_MS) {
            if (!checkSafety()) break;
            digitalWrite(PIN_CONTACTOR_CMD, HIGH);
            contactorRequestSince = now;
            setState(ST_CONTACTOR_VERIFY);
          }
        } else {
          prechargeStableSince = 0;
        }
        break;
      }

      case ST_CONTACTOR_VERIFY:
        allMotorEnablesOff();
        digitalWrite(PIN_CONTACTOR_CMD, HIGH);

        if (digitalRead(PIN_ARM_SWITCH) != HIGH) {
          powerRequestsOff();
          setState(ST_OFF);
          break;
        }
        if (digitalRead(PIN_CONTACTOR_FB) == HIGH) {
          // Main contactor feedback is confirmed; remove pre-charge.
          digitalWrite(PIN_PRECHARGE_CMD, LOW);
          setState(ST_READY);
        } else if (now - contactorRequestSince >
                   CONTACTOR_FEEDBACK_TIMEOUT_MS) {
          latchFault(F_CONTACTOR_FEEDBACK);
        }
        break;

      case ST_READY:
        // IA-02 release: propulsion remains inhibited.
        allMotorEnablesOff();
        digitalWrite(PIN_PRECHARGE_CMD, LOW);
        digitalWrite(PIN_CONTACTOR_CMD, HIGH);

        if (digitalRead(PIN_CONTACTOR_FB) != HIGH) {
          latchFault(F_CONTACTOR_FEEDBACK);
        }
        if (digitalRead(PIN_ARM_SWITCH) != HIGH) {
          powerRequestsOff();
          setState(ST_OPEN_VERIFY);
        }
        break;

      case ST_OPEN_VERIFY:
        powerRequestsOff();
        if (digitalRead(PIN_CONTACTOR_FB) == LOW) {
          setState(ST_OFF);
        } else if (now - stateSince > CONTACTOR_FEEDBACK_TIMEOUT_MS) {
          latchFault(F_CONTACTOR_FEEDBACK);
        }
        break;

      case ST_FAULT:
        powerRequestsOff();
        break;
    }
  }

  if (now - lastTelemetry >= TELEMETRY_INTERVAL_MS) {
    lastTelemetry = now;
    sendTelemetry();
  }
}