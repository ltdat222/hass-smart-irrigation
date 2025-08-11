import serial

ser = serial.Serial('COM4', 9600)  # chỉnh lại đúng COM nếu cần

print("Listening...")

while True:
    line = ser.readline().decode(errors='ignore').strip()
    if line:
        print(">>", line)
