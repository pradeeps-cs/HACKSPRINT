# LUNA BOT prototype hardware ratings

This reference follows the 21 purchase lines in the prototype BOM. It covers the ground rover and its front and rear cameras. Component temperatures refer to the condition stated by the source. **Confirm** means an exact assembly or SKU limit still needs a datasheet, supplier confirmation, or bench measurement. A supply or protection rating does not establish actual operating current.

## Compute and perception

| BOM | Component | Qty | Voltage or interface | Current or power | Operating temperature | Source |
| --- | --- | ---: | --- | --- | --- | --- |
| 1 | Jetson Orin Nano Super 8 GB developer kit | 1 | DC barrel input. Confirm the carrier-board input range and polarity before using the proposed 12 V rail. | Measure total input with the SSD, LiDAR processing and both cameras active. Verify the delivered adapter and carrier revision. | Confirm system ambient limit with the installed cooling and enclosure. | [NVIDIA hardware guide][orin] |
| 2 | EVM 256 GB M.2 2280 NVMe SSD | 1 | 3.3 V through the M.2 connector. | Confirm peak current from the exact SSD label or datasheet. It is part of the Jetson load. | 0 to +70 °C, vendor-listed. | [MD Computers][ssd] |
| 3 | TP-Link UH700 powered USB hub | 1 | 12 V DC via its adapter. USB 3 Type-A ports. | 2 A adapter output rating for the listed revision. Check the supplied adapter and total connected USB loads. | Confirm for the supplied hardware revision. | [TP-Link India][hub] |
| 4 | STM32 NUCLEO-H753ZI | 1 | 5 V via the USB power input. STM32 GPIO uses 3.3 V logic. | Measure the board plus attached peripherals. Verify individual pin limits before wiring encoders. | Confirm board assembly ambient rating. | [STMicroelectronics][stm] |
| 5 | Unitree L2 3D LiDAR | 1 | Planned 12 V peripheral rail. Confirm the delivered adapter, input range and harness pinout with Unitree before wiring. | Supplier lists 10 W. Unitree reports up to 13 W during self-heating. At 12 V that is about 1.08 A. | Confirm full range. Unitree describes self-heating behavior at ambient temperatures between −10 and +30 °C. | [Unitree L2][l2] · [Geekobot][l2vendor] |
| 6 | Front RealSense D455 RGB and depth camera | 1 | 5 V USB. Use a direct USB 3 connection to the Jetson. | 3.46 W at the datasheet’s maximum-mode test point, roughly 0.69 A at 5 V. Measure with the selected streams and IR projector settings. | 0 to +35 °C powered ambient, validated. | [RealSense D400 datasheet, Tables 3-55 and 7-9][d455] |
| 7 | Rear Logitech C270 HD camera | 1 | 5 V via USB-A. | Confirm camera draw. Reserve 0.5 A of USB budget as a planning allowance. | Confirm with Logitech for the supplied SKU. | [Logitech India][rear] |
| 8 | Pololu #3415 VL53L1X ToF carrier | 4 | 2.6–5.5 V VIN. Use the appropriate voltage for connected I²C logic. | 20 mA typical active ranging and up to 40 mA peak per carrier in Pololu’s current spec. Budget up to 160 mA for four. | Confirm assembled carrier range. | [Pololu #3415][tof] |
| 9 | Adafruit BNO085 IMU breakout | 1 | 3.3 V or 5 V breakout supply with level shifting. | Confirm actual current in the selected fusion mode. | Confirm assembled breakout range. | [Adafruit #4754][imu] |

## Mobility and data cabling

| BOM | Component | Qty | Voltage or interface | Current or power | Operating temperature | Source |
| --- | --- | ---: | --- | --- | --- | --- |
| 10 | ThinkRobotics 37 mm 107 RPM encoder gearmotor | 4 | 24 V nominal motor. Vendor lists 3.3–5 V encoder supply. | At 24 V, vendor lists <0.11 A no load, <0.65 A at rated load and 3.1 A at stall per motor. | Confirm motor and encoder ambient limits. | [ThinkRobotics 24 V / 107 RPM variant][motor] |
| 11 | Cytron MDDS30 motor driver | 2 | 7–35 V DC input. 3.3–5 V control input per supplier. | Up to 30 A continuous and 80 A for 1 second per channel per supplier. Confirm cooling and the measured current for these motors. | Confirm the ambient rating and current derating from the delivered controller manual. | [Robokits MDDS30][driver] |
| 12 | UGREEN 20882 USB-A to USB-C cable | 1 | 5 V USB use in this design. Listed for USB 3 data up to 5 Gb/s. | Vendor cable rating up to 3 A. The host port and device determine available current. | Confirm cable jacket rating for routing and enclosure temperature. | [UGREEN India][usb] |
| 13 | D-Link 1 m Cat6 UTP cable | 1 | Ethernet data to the LiDAR network port. | No supply current budget for this data-only connection. Use the dedicated LiDAR power harness. | Confirm cable jacket rating if needed. | [TPSTECH][eth] |

## Battery, regulators and protection

| BOM | Component | Qty | Voltage rating | Current or power rating | Operating temperature | Source |
| --- | --- | ---: | --- | --- | --- | --- |
| 14 | Custom 8S LiFePO₄ battery pack | 1 | Target 25.6 V nominal and 29.2 V fully charged. | Target 40 Ah and ≥40 A continuous discharge. 1,024 Wh nominal. Confirm pack/BMS pulse rating, discharge cutoff and accepted charging current. | Confirm separate charge and discharge limits and the BMS temperature protections on the written quote. | [Glannu custom-pack quote][battery] |
| 15 | Tridev 8S LiFePO₄ charger | 1 | 100–240 V AC, 50/60 Hz input. 29.2 V DC output. | 5 A charge output using CC/CV. Verify connector, polarity and pack acceptance. | Confirm charger ambient range and ventilation clearance. | [Tridev][charger] |
| 16 | G-Energy GEMUD8401210 DC–DC converter | 2 | 8–40 V DC input to 12 V DC output. | 10 A / 120 W output maximum per unit. Allocate one to compute and one to the 12 V peripherals. | Confirm the temperature-dependent load limit and mounting requirements with the supplier. | [G-Energy][dc12] |
| 17 | G-Energy GEPSD240505 5 V converter | 1 | 9–36 V DC input to 5 V DC output per supplier specifications. Verify the delivered label against the listing. | 5 A / 25 W output maximum. | −40 to +80 °C listed. Confirm current derating in the installed enclosure. | [Roboway][dc5] |
| 18 | RoboticsDNA latching emergency-stop switch | 1 | Use the normally closed contact in the control circuit. Obtain the switch’s exact DC switching rating. | Confirm DC breaking duty and coil inrush capability, or use a rated interface. Size it for the control circuit. | Confirm for the delivered switch. | [RoboticsDNA][stop] |
| 19 | TE Kilovac EV200AAANA contactor | 1 | 9–36 V DC coil. EV200 main contacts rated for the 12–900 V DC family range, subject to load and switching limits. | Coil inrush up to 3.8 A for up to 130 ms. Average hold current is 0.07 A at 24 V. The datasheet’s 500 A carry figure applies with its specified conductors and conditions. | −40 to +85 °C operating ambient. | [TE EV200 datasheet][contactor] |
| 20 | Littelfuse 0498040.M MIDI fuse | 2 | 32 V DC maximum. | 40 A nominal fuse rating. Supplier lists 1 kA interrupt rating. Check fuse sizing and prospective fault current before ordering. | −40 to +125 °C listed. Apply the manufacturer’s temperature derating. | [Mouser India][fuse] |
| 21 | Littelfuse 0498900.TXN MIDI holder | 1 | 58 V DC listed. The installed 32 V fuse sets the lower voltage limit for the pair. | The distributor lists 200 A in the SKU table and 150 A continuous in the series overview. Get the exact assembly rating with terminals and conductors from the supplier. | Confirm exact holder and terminal temperature limits. | [Mouser India][holder] |

## Checks before ordering or powering up

- **Battery and motor bus.** Measure the DC bus at full charge and during braking. Verify the 24 V motors’ allowable voltage or apply a validated voltage/current limit. The MDDS30 has a 35 V input limit and the proposed fuse is rated 32 V DC. Check the design for regenerative voltage rise and confirm the BMS behavior during braking.
- **Budget at the correct side of the converter.** A 120 W load on one 12 V converter would draw about 6.1 A from a 22 V battery at 90% efficiency. This is a sizing example. A 10 A output rating is not a 10 A battery draw.
- **Measure coincident loads.** The previous 600 W battery-side peak assumption is about 27 A at 22 V. Measure drive startup and the college-built drill separately, with both cameras, LiDAR and compute running. Check the battery, fuse time-current curve, wiring and connectors using the measured peaks.
- **Check the installed thermal limits.** The front D455 validates powered ambient operation through +35 °C. Measure enclosure air and regulator temperatures under sustained load. Obtain the remaining BOM temperature limits before claiming an overall rover operating range.

[orin]: https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/latest/hardware_layout.html
[ssd]: https://mdcomputers.in/product/evm-256gb-nvme-ssd
[hub]: https://www.tp-link.com/in/home-networking/computer-accessory/uh700/
[stm]: https://www.st.com/en/evaluation-tools/nucleo-h753zi.html
[l2]: https://www.unitree.com/L2/
[l2vendor]: https://geekobot.in/in/products/unitree-robotics-4d-lidar-l2-360-96-fov-30m-range-64k-points-s-3-axis-imu
[d455]: https://www.realsenseai.com/wp-content/uploads/2026/03/RealSense-D400-Series-Datasheet-Mar-2026.pdf
[rear]: https://www.logitech.com/en-in/shop/p/c270-hd-webcam
[tof]: https://www.pololu.com/product/3415
[imu]: https://www.adafruit.com/product/4754
[motor]: https://thinkrobotics.com/products/37mm-encoder-dc-metal-gearmotors?country=IN&currency=INR&variant=15980971851848
[driver]: https://robokits.co.in/motor-drives-drivers/rhino-cytron-dc-motor-drivers/cytron-smart-drive-dual-dc-motor-driver-7v-35v-30amp--mdds30-original?cPath=2_71_535
[usb]: https://ugreenindia.com/products/ugreen-1m-usb-3-0-type-a-male-to-usb-c-male-cable-nickel-plated-connectors-model-20882
[eth]: https://www.tpstech.in/products/dlink-cat6-patch-cord-1m
[battery]: https://store.glannu.com/product/custom-battery-packs-84bd
[charger]: https://tridevchargers.com/product/24v-cut-off-29-2v-5amps-lifepo%E2%82%84-battery-charger-adapter-smart-charger-with-metal-body-power-cord-included/
[dc12]: https://genergy.in/products/g-energy-gemud8401210-8v-40v-to-12v-10a-120w-dc-to-dc-converter-ip68-buck-boost-converter
[dc5]: https://roboway.in/shop/g-energy-gepsd24055-12v-24v-to-5v-5a-25w-dc-to-dc-converter-ip68-buck-converter/
[stop]: https://roboticsdna.in/product/16mm-3-pins-1no1nc-plastic-mushroom-head-emergency-stop-push-switch-f-rotary/
[contactor]: https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=5-1773450-5_sec7_EV200A&DocType=CS&DocLang=English&DocFilename=ENG_CS_5-1773450-5_sec7_EV200A_0313_._5-1773450-5_Sec7_EV200A.pdf
[fuse]: https://www.mouser.in/en/ProductDetail/Littelfuse/0498040.M?qs=rkYlxpo0zrEnN6vXJ2Pdig%3D%3D
[holder]: https://www.mouser.in/en/ProductDetail/Littelfuse/0498900.TXN?qs=HajOXEQkkfoma0cmncoliw%3D%3D
