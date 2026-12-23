# IA-02 — Laboratory Electrical Foundation

Status: engineering specification; not yet electrically commissioned.

## 1. Test separation

The vehicle propulsion system and dynamo research bench are separate assemblies. They share a data format only. Do not connect Battery B to the vehicle propulsion bus or parallel Battery A and Battery B.

### Dynamo bench power path

Bench supply / Battery A (through its own protection)
→ drive-motor controller
→ bench drive motor
→ torque transducer
→ guarded coupling
→ dynamo
→ three-phase rectifier (if AC output)
→ DC-link protection
→ current-limited LiFePO4 charger
→ Battery B BMS
→ Battery B.

The dynamo bench must have its own emergency stop, mechanical guard, overspeed protection and DC disconnect. The Arduino vehicle supervisor must not be the sole protection for the dynamo bench.

## 2. Provisional ratings to verify against datasheets

| Item | Baseline target | Release condition |
|---|---|---|
| Battery A | 16S LiFePO4, 51.2V nominal, 30Ah | Cell datasheet, BMS and pack assembly verified |
| Battery B | 16S LiFePO4, 51.2V nominal, 10Ah | Independent BMS and charge limits verified |
| Battery A BMS | At least 100A continuous target | Actual cell discharge rating and fault current coordination verified |
| Battery B BMS | At least 20A continuous target | Actual cell charge/discharge limits verified |
| Battery B charge | Initial software ceiling 5A | Must be no greater than cell/BMS/charger rating |
| Hub motors | 4 × 500W continuous | Exact voltage, speed, phase current, torque and thermal data obtained |
| Motor controllers | 4 independent BLDC controllers | Absolute DC input rating exceeds maximum pack voltage with margin |
| Main fuse | 100A provisional only | Cable protection, BMS fault current and time-current coordination calculated |
| Main contactor | DC-rated, ≥75V class is not sufficient by label alone | DC interruption rating and fault coordination documented |
| Main bus components | ≥75V DC rated target | Transients and actual maximum voltage checked |
| Main cable | 35mm² preliminary short-run target | Ampacity, ambient temperature, bundling, length and voltage drop calculated |
| Motor branch cable | 4–6mm² preliminary | Actual RMS current and installation conditions calculated |
| Branch fuses | 25–30A provisional | Matched to motor controller and cable manufacturer limits |
| Pre-charge | Calculated from measured DC-link capacitance | Pulse energy, resistor temperature and closure threshold validated |

These are procurement filters, not authority to connect components. A nominal 48V LiFePO4 16S pack can reach 58.4V at a 3.65V/cell charge ceiling; use the cell manufacturer's actual permitted limits.

## 3. Pre-charge design

Measure the total DC-link capacitance of all connected motor controllers. Calculate:

- Time constant: τ = R × C.
- Initial resistor power: P₀ = V² / R.
- Stored capacitor energy: E = ½ × C × V².

Select a pulse-rated resistor and relay from these calculated values and the required restart interval. The controller must compare measured DC-link voltage with measured battery voltage. A fixed delay alone is not an acceptable pre-charge validation.

For this laboratory release, the Arduino firmware leaves all motor-enable outputs LOW even after reaching READY. A separate validated motor-control release is required.

## 4. Measurement points

| ID | Measurement | Sign convention |
|---|---|---|
| M1 | Battery A voltage/current | Positive current = discharge; negative = charge |
| M2 | Vehicle DC-link voltage/current | Positive = power from battery toward load |
| M3 | Battery B voltage/current | Positive = discharge; negative = charge |
| M4 | Dynamo rectifier output voltage/current | Positive = generated DC output |
| M5 | Dynamo shaft torque/RPM | Positive = mechanical power into dynamo |
| M6 | Bench drive-motor DC input voltage/current | Positive = electrical input |
| M7 | TEG regulated output voltage/current | Positive = harvested output |
| M8 | Piezo regulated output voltage/current | Positive = harvested output |
| M9 | Recovery-converter input power | Positive = recovery subsystem consumption |
| M10 | Auxiliary controller and instrumentation power | Positive = auxiliary consumption |

Do not count both a converter's input and output as separate recovered energy sources. Record each boundary separately and reconcile the conversion loss.

## 5. Mechanical instrumentation

Install the torque transducer in the dynamo shaft power path, with a tachometer/encoder on the same shaft. Guard all rotating couplings and exposed shafts. The guard must be installed before rotation tests. Use independent overspeed protection, not firmware alone.

Shaft power:

P_shaft(W) = 2π × RPM × torque(N·m) / 60.

Electrical DC power:

P_DC(W) = voltage(V) × signed_current(A).

## 6. Test sequence

1. Visual inspection and continuity tests with all batteries disconnected.
2. Verify polarity, protective earth/chassis bonding strategy, insulation and enclosure.
3. Test emergency-stop hardware and safety relay using a current-limited control supply.
4. Verify that all contactor and motor-enable driver outputs default OFF during boot, reset and cable disconnection.
5. Test sensors against calibrated instruments without energizing traction power.
6. Verify pre-charge calculations using measured DC-link capacitance and a current-limited low-energy setup.
7. Test contactor feedback and welded-contact detection logic.
8. Run dynamo bench with a guarded, current-limited drive source and independent overspeed protection.
9. Validate dynamo electrical output and Battery B charging with a current-limited charger and BMS limits.
10. Test TEG and piezo subsystems independently.
11. Reconcile all measured energy boundaries and uncertainties.
12. Only after independent review, consider a controlled propulsion-bus test.

## 7. IA-02 exit criteria

- All component datasheets collected and cross-checked.
- Fuse/cable/contactor coordination documented.
- Emergency-stop hardware tested independently of Arduino and ESP32.
- Sensor calibration records complete.
- Pre-charge resistor pulse rating and threshold validated.
- Contactor auxiliary feedback verified.
- Firmware static review and bench simulation complete.
- No motor enable possible in the current firmware release.
- Energy balance closes within documented instrument uncertainty.
