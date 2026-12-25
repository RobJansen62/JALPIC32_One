#
# Title: JALPIC control program.
#
# Author: Rob Jansen, Copyright (c) 2019..2019, all rights reserved.
#
# Adapted-by:
#
# Compiler:
#
# This file is part of jallib (https://github.com/jallib/jallib)
# Released under the BSD license (http://www.opensource.org/licenses/bsd-license.php)
#
# Sources:
#
# Description: This script handles the programming of the application PIC on the 
#              JALPIC One development board. It servers as an interface between 
#              JalEdit or JalIDE and the JALPIC One board to ease the programming 
#              process or as interface to ease manual programmig of the application PIC.
#
#              Response format is: b'0\r\n' for 0 (OK) or b'1\r\n' for 1 (not OK).


import sys
import os
import serial
from time import sleep

# Serial settings.
default_baudrate = 115200
ser = serial.Serial()

# Set the default comport. Default is com3 under Windows.
def get_default_comport():
    if sys.platform.startswith('linux'):
        return "/dev/ttyACM0"
    elif sys.platform.startswith('darwin'):
        return "/dev/ttyACM0"
    else:
        return "com3"

# Initialize and open the serial port. Returns True when successful.
def serial_init():
    ser.port = comport
    ser.baudrate = default_baudrate
    ser.bytesize = 8
    ser.parity = 'N'
    ser.stopbits = 1
    ser.timeout = 30  # 30 second wait timeout for reading response. Programming may take some time.
    ser.xonxoff = 0
    ser.rtscts = 1  # RTS/CTS must be enabled!
    try:
        ser.open()
        if ser.is_open:
            port_is_open = True
        else:
            port_is_open = False
    except:
        port_is_open = False
    if port_is_open:
        return True
    else:
        print("Could not open serial port:",comport)
        return False

def serial_end():
    try:
        ser.close()
    except:
        pass

# Copy the file, wait for a response after each line that was sent
# before sending the next line from the file. 
def copy_file():
    fr = open(hexfile, "r")
    newline = fr.readline()
    result = True
    while (newline != "") and (result == True):
        ser.write(newline.encode(encoding = 'ascii', errors = 'strict'))
        # Wait for response.
        result = (ser.readline() == b'0\r\n')
        newline = fr.readline()
    return result

# Erase flash works without the flash agent.
def erase_flash():
    print("Erasing Flash ...")
    ser.write(b'!E\r\n')
    response = ser.readline()
    if (response == b'0\r\n'):
        print("Flash erased")
        return True
    else:
        print("Flash not erased")
        return False

# Blank check needs the flash agent.
def blank_check_flash():
    print("Blank checking device ...")
    ser.write(b'!B\r\n')
    response = ser.readline()
    if (response == b'0\r\n'):
        print("Flash is blank")
        return True
    else:
        print("Flash is not blank")
        return False

# Programmer needs the flash agent.
def program_file():
    ser.write(b'!P\r\n')
    response = ser.readline()
    if (response == b'0\r\n'):
        print("Programming device ...")
        if copy_file():
            print("Programming completed")
            return True
        else:
            print("Programming failed")
            return False
    else:
        print("Programming not started")

# Verification needs the flash agent.
def verify_file():
    ser.write(b'!V\r\n')
    response = ser.readline()
    # Response format is: b'0\r\n' for 0 (OK) or b'1\r\n' for 1 (not OK).
    if (response == b'0\r\n'):
        print("Verifying device ...")
        if copy_file():
            print("Verification completed")
            return True
        else:
            print("Verification failed")
            return False
    else:
        print("Verification not started")


if __name__ == "__main__":
    # Main program starts here.
    print("Script for programming the JALPIC32 development board.")
    comport = get_default_comport()
    # If 2 arguments are given we assume the default port.
    if (len(sys.argv) == 2):
        hexfile = sys.argv[1]
    elif (len(sys.argv) == 3):
        hexfile = sys.argv[1]
        comport = sys.argv[2]
    else:
        print("Arguments must be <file> and optional <comport>.")
        print("If no <comport> is given, the program uses:", comport)
        sys.exit(1)

    # Check if file exists.
    if os.path.isfile(hexfile): 
        all_ok = True
    else:
        print("File not found:",hexfile)
        all_ok = False
		
    # No nested if's to make the program more readable.
    if all_ok:
        all_ok = serial_init()
    if all_ok:
        all_ok = erase_flash()
    if all_ok:
        all_ok = blank_check_flash()
    if all_ok:
        all_ok = program_file()
    if all_ok:
        all_ok = verify_file()
    if all_ok:
        serial_end()
        print("All done!")
        sys.exit(0)
    else:
        serial_end()
        sys.exit(1)
