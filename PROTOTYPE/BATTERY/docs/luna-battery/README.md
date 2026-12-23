# Battery choice for the LUNA rover prototype

**Use a factory-assembled 25.6 V, 40 Ah LiFePO₄ pack with a built-in battery management system (BMS).** This is a starting choice for the ground prototype. Confirm it against the actual motor and controller specifications before buying.

| Item | Prototype target |
|---|---|
| Cell | 3.2 V nominal, 40 Ah, at least 40 A continuous discharge |
| Cell arrangement | 8S1P, eight cells in series |
| Pack | 25.6 V nominal, 29.2 V fully charged, 1,024 Wh nominal |
| Pack and BMS rating | At least 40 A continuous, with a surge rating that covers motor startup |
| Charger | Manufacturer-approved 8S LiFePO₄ charger |

## Why this pack

The example mission assumes **160 W average for 3 hours** and a **600 W peak**. It needs 480 Wh at the loads. Allowing 80% usable battery capacity, 90% delivery efficiency, and 20% energy margin gives a target of **800 Wh nominal**. The proposed pack provides **1,024 Wh nominal**. At 600 W and a 22 V low-end design voltage, the pack supplies about **27 A**, before startup surges.

## How to use it in the prototype

Use the protected battery bus for the drive and center-drill controllers, and regulated DC–DC converters for the computer, camera and LiDAR. Verify that both motor controllers can accept **29.2 V** when the pack is full. Measure drive and drill startup currents, then confirm the pack, BMS, fuse and wiring ratings. The rover stops driving before drilling, so size for the higher of the two operating peaks with the electronics powered in both cases.

## Cell layout

![Eight 3.2 V, 40 Ah cells in series](images/battery_cell_layout.png)

## Prototype power layout

![Battery bus branches for drive, drill and electronics](images/prototype_power_layout.png)
