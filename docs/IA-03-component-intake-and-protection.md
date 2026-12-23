# IA-03 — Component Datasheet Intake and Protection Coordination

Date: 2026-12-23
Status: OPEN — design inputs not yet supplied
Applies to: stationary 48V-class laboratory prototype; not a road-vehicle release

## 1. Purpose and release rule

IA-03 converts the frozen concept into a component-specific electrical design. No final protective-device or conductor rating may be assigned from nominal motor wattage alone. No traction or dynamo-bench battery may be energized until the relevant design gate is signed off.

The four-wheel concept remains four independent 500W BLDC hub motors (2kW aggregate nominal). Battery A and Battery B remain electrically separate. The motor-driven dynamo experiment is a separate laboratory subsystem and must not be interpreted as an energy source.

## 2. Datasheet intake register

Record manufacturer, exact model, document revision/date, source URL or file, and the page/table supporting every value. Mark unavailable values as UNKNOWN; do not infer them from product titles or marketing descriptions.

### 2.1 Hub motor — obtain one record per wheel motor

| Required field | Value / evidence |
|---|---|
| Manufacturer and exact model | UNKNOWN |
| Rated voltage and permitted operating range | UNKNOWN |
| Rated mechanical power and duty rating | UNKNOWN |
| Continuous and peak phase current | UNKNOWN |
| Continuous and peak torque; duration | UNKNOWN |
| Rated and maximum RPM | UNKNOWN |
| Winding resistance / phase inductance | UNKNOWN |
| Hall/encoder type, pinout and voltage | UNKNOWN |
| Thermal sensor type and limits | UNKNOWN |
| Maximum winding/case temperature | UNKNOWN |
| IP rating, axle and mounting limits | UNKNOWN |
| Manufacturer datasheet/revision/page | UNKNOWN |

### 2.2 BLDC controller — obtain one record per motor

| Required field | Value / evidence |
|---|---|
| Manufacturer and exact model | UNKNOWN |
| DC input operating range and absolute maximum | UNKNOWN |
| Continuous / peak DC input current and duration | UNKNOWN |
| Continuous / peak phase current and duration | UNKNOWN |
| DC-link capacitance (measured or documented) | UNKNOWN |
| Pre-charge recommendation / inrush data | UNKNOWN |
| Undervoltage / overvoltage thresholds | UNKNOWN |
| Overcurrent and short-circuit protection response | UNKNOWN |
| Regeneration behavior and disable method | UNKNOWN |
| Enable, interlock, fault and feedback pinout | UNKNOWN |
| Cooling and thermal derating | UNKNOWN |
| Manufacturer datasheet/revision/page | UNKNOWN |

Regenerative operation is outside this project's requested recovery scope. Confirm that it can be disabled and document the controller's behavior on coast, fault and power-down.

### 2.3 Battery cells and BMS — record separately for Battery A and Battery B

| Required field | Battery A | Battery B |
|---|---|---|
| Cell manufacturer/model/chemistry | UNKNOWN | UNKNOWN |
| Series/parallel configuration | UNKNOWN | UNKNOWN |
| Capacity and permitted charge rate | UNKNOWN | UNKNOWN |
| Maximum charge voltage and cell limit | UNKNOWN | UNKNOWN |
| Continuous/peak discharge current and duration | UNKNOWN | UNKNOWN |
| Continuous/peak charge current and duration | UNKNOWN | UNKNOWN |
| Cell operating and charging temperature | UNKNOWN | UNKNOWN |
| BMS manufacturer/model | UNKNOWN | UNKNOWN |
| BMS charge/discharge cutoffs and delays | UNKNOWN | UNKNOWN |
| Short-circuit current/response behavior | UNKNOWN | UNKNOWN |
| Contactor/pre-charge control interface | UNKNOWN | UNKNOWN |
| Fuse recommendation and interrupt rating | UNKNOWN | UNKNOWN |
| Datasheet/revision/page | UNKNOWN | UNKNOWN |

Do not assume 58.4V is acceptable merely because the nominal architecture is 16S LiFePO4. The cell manufacturer's maximum charge voltage, BMS configuration, balancing strategy and charger profile must agree. The provisional 30Ah/10Ah capacities are planning values, not approved selections.

## 3. Protection coordination workflow

### 3.1 Establish electrical design cases

For each subsystem document:
- Maximum steady-state DC current at the worst permitted operating point.
- Peak current magnitude and duration, including startup and stall/fault cases.
- Maximum fully charged pack voltage and minimum operating voltage.
- Prospective battery short-circuit current at the installation point.
- Controller input capacitance and inrush behavior.
- Ambient temperature, enclosure, bundling, cable length and routing.
- Connector, switch, contactor and disconnect ratings at the actual DC voltage.
- Required isolation, creepage/clearance and enclosure protection.

Motor nameplate power divided by nominal bus voltage is only a first-order estimate of average input current. It is not a fuse-sizing value and does not capture phase current, acceleration, stall or fault current.

### 3.2 Fuse selection

Select a DC-rated fuse using the manufacturer's time-current curve and:
1. Confirm continuous current after temperature and enclosure derating.
2. Confirm the fuse survives legitimate startup/inrush profiles.
3. Confirm it clears the smallest credible fault current within the allowed conductor and equipment thermal limits.
4. Confirm DC voltage rating is at least the maximum pack voltage.
5. Confirm DC interrupt/breaking capacity exceeds prospective short-circuit current.
6. Verify coordination with downstream branch protection and upstream pack protection.
7. Verify the fuse holder and terminals have matching ratings.

Never select a fuse solely by multiplying nominal current by an arbitrary margin. A fuse's interrupt rating is distinct from its ampere rating.

### 3.3 Cable and connector sizing

Use the applicable local electrical/vehicle standards and cable manufacturer's ampacity tables. Account for conductor material, insulation temperature, ambient temperature, bundling, enclosure, installation method, duty cycle, length, voltage drop and fault-clearing time. Check both thermal ampacity and voltage drop. Verify connector continuous current, transient current, DC voltage, touch protection, crimp tooling and mating-cycle limits.

Voltage-drop calculation for a two-conductor copper circuit:
Vdrop = I × (2 × L × rho / A)
where L is one-way length, rho is conductor resistivity at operating temperature, and A is conductor cross-sectional area. Use manufacturer data and temperature-corrected resistivity for final work.

### 3.4 DC contactor and service disconnect

Verify rated operational voltage, continuous current, make/break current, polarity constraints, fault interruption capability (if any), coil voltage/current, economizer behavior, auxiliary feedback contacts, environmental rating and mechanical life. Do not assume a contactor can interrupt battery short-circuit current. Coordinate fuse clearing and contactor duty. Provide a lockable, accessible service disconnect appropriate to the system.

### 3.5 Pre-charge design

Measure or obtain the total DC-link capacitance for every connected controller combination. For a simple resistor pre-charge approximation:
- Time constant: tau = R × C
- Capacitor voltage: Vc(t) = Vpack × (1 - exp(-t/(R×C)))
- Initial resistor power: P0 = Vpack^2 / R
- Stored capacitor energy: E = 0.5 × C × Vpack^2

Choose a target pre-charge time and final voltage threshold from the controller manufacturer's requirements. Check resistor pulse-energy and peak-power curves, repetition interval, ambient derating, relay make/break rating and failure modes. The equations are a starting model; validate against actual wiring, controller input circuitry and measurements. Do not energize based on a software timer alone.

## 4. Safety architecture boundaries

- Battery A propulsion/bench-drive protection must be independent of the dynamo test bench.
- Battery B charger/BMS interlocks must be local to the dynamo/charger subsystem. A Battery B fault must not be silently ignored by that subsystem, but it should not be wired as an undocumented global dependency of the vehicle supervisor.
- Battery A and Battery B must never be directly paralleled.
- Use independent hardware emergency stop, safety relay/contactor drop-out, manual disconnect, correctly rated fuses and BMS protections. Firmware is supervisory only.
- Arduino outputs default to de-energized on reset, brownout, watchdog reset and communication loss.
- ESP32 telemetry remains monitoring-only; no safety-critical command path is authorized in IA-02/IA-03.
- Provide galvanic isolation or appropriate level translation between 5V Arduino UART and 3.3V ESP32 UART.
- TEG and piezo harvesters require their own input conditioning and current-limited charge interface. Measure converter quiescent consumption and output energy independently.
- No braking, solar or fuel-derived energy is included in the specified recovery experiment.

## 5. Required measurements and calculations before approval

| Item | Required evidence | Status |
|---|---|---|
| Motor and controller model match | Manufacturer compatibility documentation | BLOCKED |
| Maximum pack voltage | Cell + BMS + charger specification | BLOCKED |
| Continuous/peak current cases | Controller and BMS datasheets | BLOCKED |
| Prospective short-circuit current | Cell data / pack construction / approved method | BLOCKED |
| Main and branch fuse coordination | Time-current curves + interrupt ratings | BLOCKED |
| Cable ampacity and voltage drop | Installation details + manufacturer tables | BLOCKED |
| Contactor and disconnect | DC ratings + duty + fault coordination | BLOCKED |
| Pre-charge | DC-link capacitance + pulse-rated resistor data | BLOCKED |
| E-stop/safety relay | Schematic + independent functional test | BLOCKED |
| Sensor calibration | Traceable reference instrument records | BLOCKED |
| Firmware compilation | Exact board cores/libraries + clean build logs | BLOCKED |
| Hardware-in-loop tests | Fault injection records and safe-state evidence | BLOCKED |

## 6. Firmware and bench separation actions

1. Refactor the vehicle supervisor so Battery B / dynamo-charger faults are not implicit global propulsion interlocks.
2. Define a separate dynamo-bench safety boundary with its own BMS, charger enable, overtemperature, overcurrent and E-stop interlocks.
3. Keep all traction enable outputs deasserted until hardware design review and HIL testing pass.
4. Add explicit sensor validity/staleness checks and fail-safe handling before using measured values for interlocks.
5. Preserve signed current convention and separate energy ledgers for Battery A, Battery B, dynamo, TEG, piezo, drive motor and auxiliaries.

## 7. IA-03 exit criteria

IA-03 is complete only when exact component datasheets are attached and transcribed with evidence references; all pack voltage/current/fault cases are calculated; fuse/cable/connector/contactor/disconnect/pre-charge choices are documented and independently reviewed; the separate bench safety boundary is defined; both firmware targets compile; and hardware-in-loop fault tests demonstrate de-energized safe states.

Until those criteria pass, the project remains a documentation/software prototype. No battery energization is authorized by this document.
