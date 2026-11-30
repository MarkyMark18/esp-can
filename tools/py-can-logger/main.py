import serial
import serial.tools.list_ports
from serial.serialutil import SerialException

ESP32S3_VID = 0x303A
ESP32S3_PID = 0x1001
ESP32S3_BAUDRATE = 115200
SERIAL_TIMEOUT = 0.1 # Seconds

class SerialConfigError(Exception):
    pass

def scan_com_ports():
    ports = serial.tools.list_ports.comports()
    esp32s3_ports = []

    for port in ports:
        if port.vid == ESP32S3_VID and port.pid == ESP32S3_PID:
            esp32s3_ports.append(port.device)
    return esp32s3_ports

def find_com_port():
    port_list = scan_com_ports()

    if len(port_list) < 1:
        raise SerialConfigError("No Arduino Nano ESP32s found!")
    if len(port_list) > 1:
        raise SerialConfigError("Only one Arduino Nano ESP32 can be connected at a time!")
    return port_list[0]

def config_serial_connection():
    valid_port = find_com_port()
    ser = serial.Serial()
    ser.baudrate = ESP32S3_BAUDRATE
    ser.port = valid_port
    ser.timeout = SERIAL_TIMEOUT
    ser.open()
    print(f"Serial connection opened on port {ser.port}")
    return ser

def read_frames(ser: serial.Serial):
    try:
        while True:
            frame = ser.readline()
            
            if frame:
                print(frame.decode("ascii", errors="replace").strip())
    except KeyboardInterrupt:
        print("Ctrl+C pressed! Closing...")
    except SerialException:
        print("Lost connection with ESP32! Closing...")
    finally:
        ser.close()

def main():
    ser = config_serial_connection()
    read_frames(ser)

if __name__ == "__main__":
    main()