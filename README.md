# esp-can

A simple CAN bus frame sniffing interface, based on the ESP32-S3 and written in C using ESP-IDF and FreeRTOS.

Initial goals are to sniff CAN frames from my car's (BMW E87) PT-CAN, to learn more about CAN and with a view to use this information in future projects.

## Status

- Tested in self-test loopback mode with 10000 test frames
- Tested successfully with K-CAN (Body CAN) at 100kbps by backprobing the radio connector
- **IMPORTANT: Test frame setup currently transmits large numbers of frames over RX pin. Do not use on a live car.**

## What It Does & How It Works

- Receives frames from the TWAI controller and unpacks them into can_frame_t structs, then adds them to a FreeRTOS queue to minimise work done inside ISR
  - Frames are queued by value to avoid dangling pointers
  - Queue size is fixed to 100 items and number of frames dropped when queue is full is logged by dropped_frame_ctr
- A FreeRTOS task then retrieves frames from the queue and (See Example Output below for formatting):
  - In observe mode (default):
    - Prints the individual frame to the monitor (If PRINT_INDV_FRAMES is defined)
    - Prints the CAN frame table to the monitor every 5 seconds
  - In log mode (If LOG_MODE is defined):
    - Prints every frame in candump format so it can be saved by the Python script in the tools folder
- Test function transmit_test_twai_frames() has 2 modes:
  - CAN_TEST_DROPPED_FRAMES - Stress testing using the number of frames defined in DROPPED_FRAME_TEST_FRAMES
  - CAN_TEST_FRAME_DATA_BYTE_CHG - Transmits 2 frames per ID to test storing of previous data. Number of IDs transmitted defined in FRAME_DATA_BYTE_CHG_IDS
- Console output is set to USB Serial/JTAG to avoid frames dropping due to slow UART writes
- Compile time switch added to allow test bench and live car (listen only) modes.

## Hardware

I am using an Arduino Nano ESP32, with GPIO pin 47 used for both TWAI TX and RX in test bench mode, to enable loopback. Pins 5 (RX) and 6 (TX) have been assigned for use when connecting to the car as a precaution against accidentally transmitting CAN frames to car's PT-CAN.

## Building & Flashing

- Build using ESP-IDF v6.1 (set-target esp32s3, build, flash monitor)

## Configuration

- Use the sdkconfig that is included with the repo:
  - Configures the console output to be USB Serial/JTAG

## Example Output

Individual frame output:

```
Timestamp: 5, ID: 000, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 6, ID: 001, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 7, ID: 002, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 8, ID: 003, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 8, ID: 004, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 9, ID: 005, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 10, ID: 006, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 11, ID: 007, Data Len: 8, Data: 00 01 02 03 04 05 06 07
Timestamp: 11, ID: 000, Data Len: 8, Data: 00 01 02 03 0F 05 06 07
Timestamp: 13, ID: 002, Data Len: 8, Data: 00 01 02 03 0F 05 06 07
Timestamp: 14, ID: 004, Data Len: 8, Data: 00 01 02 03 0F 05 06 07
Timestamp: 15, ID: 006, Data Len: 8, Data: 00 01 02 03 0F 05 06 07
```

CAN frame table output:

```
|-------------------------------------------------------------------------------------------------|
| Time Since Last Change (ms) | ID  | DLC | Data                      | Previous Data             |
|-------------------------------------------------------------------------------------------------|
| 5001                        | 000 |  8  | 00 01 02 03 0F 05 06 07   | 00 01 02 03 04 05 06 07   |
|-------------------------------------------------------------------------------------------------|
| 5004                        | 001 |  8  | 00 01 02 03 04 05 06 07   |                           |
|-------------------------------------------------------------------------------------------------|
| 5000                        | 002 |  8  | 00 01 02 03 0F 05 06 07   | 00 01 02 03 04 05 06 07   |
|-------------------------------------------------------------------------------------------------|
| 5003                        | 003 |  8  | 00 01 02 03 04 05 06 07   |                           |
|-------------------------------------------------------------------------------------------------|
| 5000                        | 004 |  8  | 00 01 02 03 0F 05 06 07   | 00 01 02 03 04 05 06 07   |
|-------------------------------------------------------------------------------------------------|
| 5002                        | 005 |  8  | 00 01 02 03 04 05 06 07   |                           |
|-------------------------------------------------------------------------------------------------|
| 4999                        | 006 |  8  | 00 01 02 03 0F 05 06 07   | 00 01 02 03 04 05 06 07   |
|-------------------------------------------------------------------------------------------------|
| 5001                        | 007 |  8  | 00 01 02 03 04 05 06 07   |                           |
|-------------------------------------------------------------------------------------------------|
  Current Dropped Frames: 0
```

Log Mode candump format:

```
(34.166621) kcan 455#
(34.167481) kcan 456#56
(34.168431) kcan 457#5758
(34.169461) kcan 458#58595A
(34.170591) kcan 459#595A5B5C
(34.171821) kcan 45A#5A5B5C5D5E
(34.173131) kcan 45B#5B5C5D5E5F60
(34.174571) kcan 45C#5C5D5E5F606162
(34.176071) kcan 45D#5D5E5F6061626364
```

## Current Limitations

- Self-test loopback only
- Only configured for standard CAN IDs
- No filtering or logging of frames

## Next Steps

- Log every frame to a file on my laptop in a standard format (candump), so I can open the logs in existing tools like SavvyCAN
- Filter frames by ID, first in software and then using the TWAI hardware acceptance filter
- Decode some known signals (odometer, door status, fuel level) and confirm them by testing in the car
- Ignore rolling counter and checksum bytes when checking for changes, so the table only shows changes that mean something
- Use the captured data to learn more about CAN and potential applications (e.g. more fine-grained fuel economy analysis, if the signals I need are available on K-CAN)
  - One idea for where the project could go is an automatic journey cost calculator, which works out the fuel used on each journey and multiplies it by the price per litre
  - Another area I would like to explore is predictive maintenance, using the readings from sensors on the bus to spot early signs of wear before a fault is logged. For example, a rusted ABS ring on my car was catching on the sensor, which made the traction control kick in while driving and the cruise control drift up and down, long before it finally set off any warning lights. Comparing the four wheel speed readings over time might have shown the problem much earlier
- Add a GitHub Actions workflow to build the firmware on every push, and unit tests for the plain C parts
- Tap into the car's PT-CAN in listen-only mode, once I've found a safe way to connect that doesn't damage the wiring
