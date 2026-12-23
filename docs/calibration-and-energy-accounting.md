# Measurement Calibration and Energy Accounting

## 1. Measurement architecture

Use a calibrated DC power analyzer or isolated transducers and a calibrated acquisition chain for energy claims. The Arduino Mega is a supervisor and logger, not the reference energy meter.

Recommended measurement targets:
- Voltage channel: isolated 0–100V DC, target ≤±0.5% of reading after calibration.
- Current channel: bidirectional shunt or Hall transducer sized for the circuit, target ≤±0.5% after calibration.
- Torque transducer: target ≤±1% full-scale or better, sized to actual shaft torque.
- Speed: encoder/tachometer target ≤±0.5%.
- Temperature: calibrated RTD/thermistor, target about ±1°C.
- Time base: monotonic timer checked against a reference.

The overall energy uncertainty must be calculated from the contributing voltage, current, time and sensor uncertainties. Do not simply claim ±1% because individual sensors have that nominal specification.

## 2. Shunt example

A 100A / 75mV shunt has:

R = 0.075V / 100A = 0.00075Ω.

At 100A, dissipation is:

P = I²R = 100² × 0.00075 = 7.5W.

Use Kelvin sense connections, a suitable isolated or high-common-mode measurement amplifier, thermal mounting and a protective enclosure. Confirm that the shunt's continuous and transient ratings are adequate.

## 3. Calibration steps

1. Record instrument manufacturer, model, serial number, range and calibration due date.
2. Zero the current channel with zero current and record offset.
3. Compare voltage channels against a calibrated DMM at multiple points across the operating range.
4. Compare current channels against a reference shunt at multiple positive and negative currents.
5. Verify polarity and sign convention in both directions.
6. Compare computed power against a calibrated power analyzer.
7. Compare integrated Wh against a reference energy meter over a stable load interval.
8. Repeat at relevant operating temperatures.
9. Record gain, offset, linearity, repeatability and uncertainty.
10. Lock calibration constants to a versioned configuration file and identify the calibration certificate.

## 4. Energy integration

For signed voltage/current samples:

E_Wh = Σ(V_k × I_k × Δt_k / 3600).

Use actual elapsed time between samples, not an assumed fixed interval. Reject or flag long sample gaps. Positive battery current means discharge; negative means charge.

Keep independent accumulators for:
- Battery A discharge Wh and charge Wh.
- Battery B discharge Wh and charge Wh.
- Dynamo rectified DC output Wh.
- Dynamo charger input and Battery B charge Wh.
- TEG regulated output Wh and converter input Wh.
- Piezo regulated output Wh and converter input Wh.
- Bench drive-motor electrical input Wh.
- Auxiliary instrumentation/control Wh.

Do not sum multiple measurements of the same energy transfer as if they were independent energy sources.

## 5. Mechanical energy

P_shaft(W) = 2π × RPM × torque(N·m) / 60.

Integrate shaft power over elapsed time to obtain mechanical Wh. Ensure the torque transducer measures the actual dynamo input shaft boundary.

## 6. Recovery value

For each harvesting subsystem:

Net recovered energy = regulated energy delivered to its destination − energy consumed by its converter, control and auxiliary circuitry.

Where the converter input is drawn from a source already included in the total system input, document that boundary carefully to avoid subtracting it twice.

## 7. Closed-loop experiment

Use identical starting state-of-charge, battery temperature, ambient conditions, dynamo speed/load profile and run duration for repeat tests. Record initial and final battery energy using a validated method; do not infer precise state-of-charge from open-circuit voltage alone.

The experiment must report:
- Energy drawn from the source battery.
- Mechanical shaft energy delivered to dynamo.
- Dynamo rectified output.
- Charger output.
- Change in Battery B stored energy.
- All auxiliary and recovery-converter consumption.
- Measurement uncertainty and unexplained residual.

A positive Battery B charge total is not proof of net energy gain. The full system boundary must include the energy source that powered the bench drive motor.
