import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import pandas as pd

# Khởi tạo biến mờ
soil_moisture = ctrl.Antecedent(np.arange(0, 101, 1), 'soil_moisture')
temperature = ctrl.Antecedent(np.arange(0, 51, 1), 'temperature')
watering = ctrl.Consequent(np.arange(0, 101, 1), 'watering')

# Hàm thành viên
soil_moisture['dry'] = fuzz.trimf(soil_moisture.universe, [0, 0, 50])
soil_moisture['normal'] = fuzz.trimf(soil_moisture.universe, [30, 50, 70])
soil_moisture['wet'] = fuzz.trimf(soil_moisture.universe, [60, 100, 100])

temperature['cold'] = fuzz.trimf(temperature.universe, [0, 0, 20])
temperature['mild'] = fuzz.trimf(temperature.universe, [15, 25, 35])
temperature['hot'] = fuzz.trimf(temperature.universe, [30, 50, 50])

watering['low'] = fuzz.trimf(watering.universe, [0, 0, 40])
watering['medium'] = fuzz.trimf(watering.universe, [30, 50, 70])
watering['high'] = fuzz.trimf(watering.universe, [60, 100, 100])

# Luật mờ
rules = [
    ctrl.Rule(soil_moisture['dry'] & temperature['hot'], watering['high']),
    ctrl.Rule(soil_moisture['dry'] & temperature['mild'], watering['high']),
    ctrl.Rule(soil_moisture['dry'] & temperature['cold'], watering['medium']),
    ctrl.Rule(soil_moisture['normal'] & temperature['hot'], watering['high']),
    ctrl.Rule(soil_moisture['normal'] & temperature['mild'], watering['medium']),
    ctrl.Rule(soil_moisture['normal'] & temperature['cold'], watering['low']),
    ctrl.Rule(soil_moisture['wet'] & temperature['hot'], watering['low']),
    ctrl.Rule(soil_moisture['wet'] & temperature['mild'], watering['low']),
    ctrl.Rule(soil_moisture['wet'] & temperature['cold'], watering['low']),
]

# Tạo mô phỏng hệ thống
watering_ctrl = ctrl.ControlSystem(rules)
watering_sim = ctrl.ControlSystemSimulation(watering_ctrl)

# 👇 Nhập đầu vào tại đây
soil_input = 50
temp_input = 32
watering_sim.input['soil_moisture'] = soil_input
watering_sim.input['temperature'] = temp_input
watering_sim.compute()

# Tính mức độ thành viên
dry = fuzz.interp_membership(soil_moisture.universe, soil_moisture['dry'].mf, soil_input)
normal = fuzz.interp_membership(soil_moisture.universe, soil_moisture['normal'].mf, soil_input)
wet = fuzz.interp_membership(soil_moisture.universe, soil_moisture['wet'].mf, soil_input)

cold = fuzz.interp_membership(temperature.universe, temperature['cold'].mf, temp_input)
mild = fuzz.interp_membership(temperature.universe, temperature['mild'].mf, temp_input)
hot = fuzz.interp_membership(temperature.universe, temperature['hot'].mf, temp_input)

# In mức kích hoạt của các luật
rules_result = [
    ["dry & hot → high", round(min(dry, hot), 3)],
    ["dry & mild → high", round(min(dry, mild), 3)],
    ["dry & cold → medium", round(min(dry, cold), 3)],
    ["normal & hot → high", round(min(normal, hot), 3)],
    ["normal & mild → medium", round(min(normal, mild), 3)],
    ["normal & cold → low", round(min(normal, cold), 3)],
    ["wet & hot → low", round(min(wet, hot), 3)],
    ["wet & mild → low", round(min(wet, mild), 3)],
    ["wet & cold → low", round(min(wet, cold), 3)],
]

df = pd.DataFrame(rules_result, columns=["Luật", "Mức kích hoạt"])
print(df)

# In kết quả tưới
rounded_result = round(watering_sim.output['watering'])
print(f"\n Mức tưới fuzzy: {rounded_result}%")



