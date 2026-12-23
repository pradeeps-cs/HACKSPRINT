# LUNA BOT prototype battery capacity

The physical rover prototype uses a battery rated **10,000 mAh (10 Ah)**. Its runtime will be measured with the rover driving, drilling and powering the onboard electronics.

| Specification | Prototype value |
| --- | --- |
| Rated charge capacity | **10,000 mAh (10 Ah)** |
| Nominal pack voltage | Pending confirmation from the battery label or datasheet |
| Battery chemistry and model | Pending confirmation from the battery label or datasheet |
| Continuous and peak discharge current | Pending confirmation from the pack datasheet |
| Measured drive-and-drill runtime | Pending test |

## Capacity and runtime

Amp-hours (Ah) measure stored charge. Watt-hours (Wh) measure stored energy and let us compare packs with different voltages. The discharge rating in amps (A) tells us how much current the pack can supply continuously or briefly.

- **Nominal energy (Wh)** = nominal pack voltage (V) × capacity (Ah).
- **Estimated runtime (h)** = nominal energy (Wh) × usable energy fraction ÷ average battery-side draw (W).
- **Required capacity (Ah)** = average battery-side draw (W) × target runtime (h) ÷ (nominal pack voltage (V) × usable energy fraction). Add a design margin when sizing a new pack.

### Worked example

Assume a **25.6 V** pack, **80%** usable energy and **160 W** average draw measured at the battery. These are example inputs.

| Calculation | Example result |
| --- | --- |
| Nominal energy | 25.6 V × 10 Ah = **256 Wh** |
| Usable energy | 256 Wh × 0.80 = **204.8 Wh** |
| Estimated runtime | 204.8 Wh ÷ 160 W = **1.28 hours (about 77 minutes)** |

## Prototype validation

1. Record the battery model, nominal and full-charge voltages, chemistry and discharge ratings. Verify that the motor controllers and converters support the pack voltage range.
2. Measure voltage and current at the battery during idle, driving, drive startup, drilling and retraction, with the onboard electronics powered. Check the measured peaks against the battery's discharge limits.
3. Repeat a representative drive-and-drill cycle within the pack's operating limits. Record elapsed time, watt-hours used and the test conditions. Use those measurements to report prototype runtime and determine the capacity needed for the target demonstration.
