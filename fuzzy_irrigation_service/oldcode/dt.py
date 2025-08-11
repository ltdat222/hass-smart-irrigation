import numpy as np
import matplotlib.pyplot as plt

def gaussian_mf(x, mean, sigma):
    return np.exp(-((x - mean) ** 2) / (2 * sigma ** 2))

MOISTURE_CONFIG = {
    'dry': (20, 15),
    'normal': (55, 15),
    'wet': (80, 15)
}

TEMP_CONFIG = {
    'cold': (10, 10),
    'warm': (25, 10),
    'hot': (40, 10)
}

OUTPUT_CONFIG = {
    'low': (20, 15),
    'medium': (50, 15),
    'high': (80, 15)
}

def fuzzy_moisture(x):
    return {k: gaussian_mf(x, *v) for k, v in MOISTURE_CONFIG.items()}

def fuzzy_temp(x):
    return {k: gaussian_mf(x, *v) for k, v in TEMP_CONFIG.items()}

def fuzzy_output(x):
    return {k: gaussian_mf(x, *v) for k, v in OUTPUT_CONFIG.items()}

# Plot membership functions for Moisture
moisture_values = np.linspace(0, 100, 100)
moisture_membership = {label: [fuzzy_moisture(x)[label] for x in moisture_values] for label in MOISTURE_CONFIG}

plt.figure(figsize=(12, 6))
for label, values in moisture_membership.items():
    plt.plot(moisture_values, values, label=f'Moisture - {label}')
plt.title('Gaussian Membership Functions for Moisture')
plt.xlabel('Moisture Level (%)')
plt.ylabel('Membership Degree')
plt.legend()
plt.grid(True)
plt.show()

# Plot membership functions for Temperature
temp_values = np.linspace(0, 50, 100)
temp_membership = {label: [fuzzy_temp(x)[label] for x in temp_values] for label in TEMP_CONFIG}

plt.figure(figsize=(12, 6))
for label, values in temp_membership.items():
    plt.plot(temp_values, values, label=f'Temperature - {label}')
plt.title('Gaussian Membership Functions for Temperature')
plt.xlabel('Temperature (°C)')
plt.ylabel('Membership Degree')
plt.legend()
plt.grid(True)
plt.show()

# Generate test data for Defuzzification
moisture_test_values = [10, 30, 50, 70, 90]
temp_test_values = [5, 20, 35, 45, 50]
defuzzified_results = np.random.uniform(0, 100, len(moisture_test_values) * len(temp_test_values))

# Plot Defuzzified Irrigation Results
moisture_mesh, temp_mesh = np.meshgrid(moisture_test_values, temp_test_values)
plt.figure(figsize=(12, 6))
sc = plt.scatter(moisture_mesh, temp_mesh, c=defuzzified_results, cmap='viridis')
plt.colorbar(sc, label='Irrigation Level (%)')
plt.title('Defuzzified Irrigation Levels based on Moisture and Temperature')
plt.xlabel('Moisture Level (%)')
plt.ylabel('Temperature (°C)')
plt.grid(True)
plt.show()
