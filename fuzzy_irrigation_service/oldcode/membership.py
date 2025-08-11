import numpy as np
import matplotlib.pyplot as plt

# Tạo trục giá trị cho từng biến
x_moisture = np.linspace(0, 100, 500)
x_temp = np.linspace(0, 50, 500)
x_watering = np.linspace(0, 100, 500)

# Hàm thành viên - Độ ẩm đất
moisture_dry = np.piecewise(
    x_moisture,
    [x_moisture <= 0, (x_moisture > 0) & (x_moisture <= 50), x_moisture > 50],
    [1, lambda x: (50 - x) / 50, 0])
moisture_normal = np.piecewise(
    x_moisture,
    [x_moisture <= 30, (x_moisture > 30) & (x_moisture <= 50),
     (x_moisture > 50) & (x_moisture <= 70), x_moisture > 70],
    [0, lambda x: (x - 30) / 20, lambda x: (70 - x) / 20, 0])
moisture_wet = np.piecewise(
    x_moisture,
    [x_moisture <= 60, (x_moisture > 60) & (x_moisture <= 100), x_moisture > 100],
    [0, lambda x: (x - 60) / 40, 1])

# Vẽ biểu đồ - Độ ẩm đất
plt.figure(figsize=(8, 4))
plt.plot(x_moisture, moisture_dry, label='Dry')
plt.plot(x_moisture, moisture_normal, label='Normal')
plt.plot(x_moisture, moisture_wet, label='Wet')
plt.title('Hàm thành viên - Độ ẩm đất (%)')
plt.xlabel('Độ ẩm (%)')
plt.ylabel('Mức độ thuộc')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("membership_soil_moisture.png", dpi=300)
plt.show()

# Hàm thành viên - Nhiệt độ
temp_cold = np.piecewise(
    x_temp,
    [x_temp <= 0, (x_temp > 0) & (x_temp <= 20), x_temp > 20],
    [1, lambda x: (20 - x) / 20, 0])
temp_mild = np.piecewise(
    x_temp,
    [x_temp <= 15, (x_temp > 15) & (x_temp <= 25),
     (x_temp > 25) & (x_temp <= 35), x_temp > 35],
    [0, lambda x: (x - 15) / 10, lambda x: (35 - x) / 10, 0])
temp_hot = np.piecewise(
    x_temp,
    [x_temp <= 30, (x_temp > 30) & (x_temp <= 50), x_temp > 50],
    [0, lambda x: (x - 30) / 20, 1])

# Vẽ biểu đồ - Nhiệt độ
plt.figure(figsize=(8, 4))
plt.plot(x_temp, temp_cold, label='Cold')
plt.plot(x_temp, temp_mild, label='Mild')
plt.plot(x_temp, temp_hot, label='Hot')
plt.title('Hàm thành viên - Nhiệt độ (°C)')
plt.xlabel('Nhiệt độ (°C)')
plt.ylabel('Mức độ thuộc')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("membership_temperature.png", dpi=300)
plt.show()

# Hàm thành viên - Mức tưới
watering_low = np.piecewise(
    x_watering,
    [x_watering <= 0, (x_watering > 0) & (x_watering <= 40), x_watering > 40],
    [1, lambda x: (40 - x) / 40, 0])
watering_medium = np.piecewise(
    x_watering,
    [x_watering <= 30, (x_watering > 30) & (x_watering <= 50),
     (x_watering > 50) & (x_watering <= 70), x_watering > 70],
    [0, lambda x: (x - 30) / 20, lambda x: (70 - x) / 20, 0])
watering_high = np.piecewise(
    x_watering,
    [x_watering <= 60, (x_watering > 60) & (x_watering <= 100), x_watering > 100],
    [0, lambda x: (x - 60) / 40, 1])

# Vẽ biểu đồ - Mức tưới
plt.figure(figsize=(8, 4))
plt.plot(x_watering, watering_low, label='Low')
plt.plot(x_watering, watering_medium, label='Medium')
plt.plot(x_watering, watering_high, label='High')
plt.title('Hàm thành viên - Mức tưới (%)')
plt.xlabel('Mức tưới (%)')
plt.ylabel('Mức độ thuộc')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("membership_watering.png", dpi=300)
plt.show()
