import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
#Cái cũ đời 1
# Biến mờ đầu vào
soil = ctrl.Antecedent(np.arange(0, 101, 1), 'soil')
temp = ctrl.Antecedent(np.arange(0, 51, 1), 'temp')

# Biến mờ đầu ra
irrigation = ctrl.Consequent(np.arange(0, 101, 1), 'irrigation')

# Membership functions
soil['dry'] = fuzz.trimf(soil.universe, [0, 0, 40])
soil['medium'] = fuzz.trimf(soil.universe, [30, 50, 70])
soil['wet'] = fuzz.trimf(soil.universe, [60, 100, 100])

temp['cold'] = fuzz.trimf(temp.universe, [0, 0, 20])
temp['normal'] = fuzz.trimf(temp.universe, [15, 25, 35])
temp['hot'] = fuzz.trimf(temp.universe, [30, 50, 50])

irrigation['low'] = fuzz.trimf(irrigation.universe, [0, 0, 30])
irrigation['medium'] = fuzz.trimf(irrigation.universe, [20, 50, 80])
irrigation['high'] = fuzz.trimf(irrigation.universe, [70, 100, 100])

# Luật mờ
rules = [
    ctrl.Rule(soil['dry'] & temp['hot'], irrigation['high']),
    ctrl.Rule(soil['dry'] & temp['normal'], irrigation['high']),
    ctrl.Rule(soil['medium'] & temp['hot'], irrigation['medium']),
    ctrl.Rule(soil['medium'] & temp['normal'], irrigation['medium']),
    ctrl.Rule(soil['wet'], irrigation['low']),
]

system = ctrl.ControlSystem(rules)
simulation = ctrl.ControlSystemSimulation(system)

def compute_irrigation(soil_val, temp_val):
    simulation.input['soil'] = soil_val
    simulation.input['temp'] = temp_val
    simulation.compute()
    return simulation.output['irrigation']
