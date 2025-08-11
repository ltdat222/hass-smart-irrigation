import appdaemon.plugins.hass.hassapi as hass
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import datetime
import threading
import time

class FuzzyWatering(hass.Hass):

    def initialize(self):
        self.log("Khoi dong FuzzyWatering...")

        try:
            # Đọc entity ID từ input_select (chỉnh được từ UI)
            self.soil_sensor = self.get_state(self.args["soil_sensor_selector"])
            self.temp_sensor = self.get_state(self.args["temperature_sensor_selector"])
            self.switch_entity = self.get_state(self.args["switch_selector"])
            self.enable_switch = self.args.get("enable_switch")
        except KeyError as e:
            self.error(f"Thieu cau hinh: {e}")
            return

        try:
            self.setup_fuzzy_system()
        except Exception as e:
            self.error(f"Loi khi khoi tao he thong fuzzy: {e}")
            return

        self.last_watering_level = None
        self.watering_in_progress = False

        self.run_every(self.calculate_watering_level, self.datetime() + datetime.timedelta(seconds=10), 60) #(second=5), 3600(chỉnh sang một tiếng)

        self.listen_state(self.sensor_changed, self.soil_sensor)
        self.listen_state(self.sensor_changed, self.temp_sensor)

        self.log("Da hen gio kiem tra tuoi moi 1 phut va khi cam bien thay doi.")

    def setup_fuzzy_system(self):
        self.soil_moisture = ctrl.Antecedent(np.arange(0, 101, 1), 'soil_moisture')
        self.temperature = ctrl.Antecedent(np.arange(0, 51, 1), 'temperature')
        self.watering = ctrl.Consequent(np.arange(0, 101, 1), 'watering')

        self.soil_moisture['dry'] = fuzz.trimf(self.soil_moisture.universe, [0, 0, 50])
        self.soil_moisture['normal'] = fuzz.trimf(self.soil_moisture.universe, [30, 50, 70])
        self.soil_moisture['wet'] = fuzz.trimf(self.soil_moisture.universe, [60, 100, 100])

        self.temperature['cold'] = fuzz.trimf(self.temperature.universe, [0, 0, 20])
        self.temperature['mild'] = fuzz.trimf(self.temperature.universe, [15, 25, 35])
        self.temperature['hot'] = fuzz.trimf(self.temperature.universe, [30, 50, 50])

        self.watering['low'] = fuzz.trimf(self.watering.universe, [0, 0, 40])
        self.watering['medium'] = fuzz.trimf(self.watering.universe, [30, 50, 70])
        self.watering['high'] = fuzz.trimf(self.watering.universe, [60, 100, 100])

        rules = [
            ctrl.Rule(self.soil_moisture['dry'] & self.temperature['hot'], self.watering['high']),
            ctrl.Rule(self.soil_moisture['dry'] & self.temperature['mild'], self.watering['high']),
            ctrl.Rule(self.soil_moisture['dry'] & self.temperature['cold'], self.watering['medium']),
            ctrl.Rule(self.soil_moisture['normal'] & self.temperature['hot'], self.watering['high']),
            ctrl.Rule(self.soil_moisture['normal'] & self.temperature['mild'], self.watering['medium']),
            ctrl.Rule(self.soil_moisture['normal'] & self.temperature['cold'], self.watering['low']),
            ctrl.Rule(self.soil_moisture['wet'] & self.temperature['hot'], self.watering['low']),
            ctrl.Rule(self.soil_moisture['wet'] & self.temperature['mild'], self.watering['low']),
            ctrl.Rule(self.soil_moisture['wet'] & self.temperature['cold'], self.watering['low']),
        ]

        system = ctrl.ControlSystem(rules)
        self.simulator = ctrl.ControlSystemSimulation(system)
        
    def calculate_watering_level(self, kwargs):
        if not self.is_enabled():
            self.log("App dang tat (qua input_boolean). Bo qua lan tinh toan.")
            return

        self.log("Tao thread xu ly fuzzy...")
        threading.Thread(target=self._calculate_watering_level_thread).start()

    def _calculate_watering_level_thread(self):
        if self.watering_in_progress:
            self.log("Dang tuoi, bo qua lan tinh toan nay.")
            return

        max_retry = 5
        retry = 0
        soil_state = None
        temp_state = None

        while retry < max_retry:
            soil_state = self.get_state(self.soil_sensor)
            temp_state = self.get_state(self.temp_sensor)

            if soil_state not in [None, "unknown", "unavailable"] and temp_state not in [None, "unknown", "unavailable"]:
                break

            self.log(f"Doi du lieu cam bien... lan {retry + 1}")
            retry += 1
            time.sleep(1)

        if retry == max_retry:
            self.error("Khong co du lieu cam bien sau khi thu toi da. Bo qua lan nay.")
            return

        try:
            soil = float(soil_state)
            temp = float(temp_state)
        except ValueError as e:
            self.error(f"Khong the chuyen doi gia tri cam bien sang float: {e}")
            return

        try:
            self.simulator.input['soil_moisture'] = soil
            self.simulator.input['temperature'] = temp
            self.simulator.compute()
            result = self.simulator.output['watering']
        except Exception as e:
            self.error(f"Loi khi tinh fuzzy: {e}")
            return

        rounded_result = round(result)

        if self.last_watering_level is None or abs(result - self.last_watering_level) >= 1.0:
            self.log(f"Do am dat: {soil}%, Nhiet do: {temp}C -> Muc tuoi: {rounded_result}%")
            self.last_watering_level = result

        self.set_value("input_number.fuzzy_watering_level", rounded_result)

        try:
            if result < 30:
                self.call_service("switch/turn_off", entity_id=self.switch_entity)
                self.log("Muc tuoi thap. Khong tuoi.")
                status_text = f"Soil: {round(soil)}%, Temp: {round(temp)}C, Muc tuoi: {rounded_result}%, Khong tuoi"
                self.set_state("input_text.fuzzy_watering_status", state=status_text)
            else:
                MAX_WATERING_TIME = 300
                watering_time = int((result / 100) * MAX_WATERING_TIME)

                self.log(f"Bat dau tuoi trong {watering_time} giay voi muc {rounded_result}%")
                self.watering_in_progress = True

                status_text = f"Soil: {round(soil)}%, Temp: {round(temp)}C, Muc tuoi: {rounded_result}%, Tuoi {watering_time}s"
                self.set_state("input_text.fuzzy_watering_status", state=status_text)

                self.call_service("switch/turn_on", entity_id=self.switch_entity)
                time.sleep(watering_time)
                self.call_service("switch/turn_off", entity_id=self.switch_entity)

                self.log(f"Tuoi hoan tat sau {watering_time} giay.")
                self.watering_in_progress = False
        except Exception as e:
            self.error(f"Loi khi dieu khien bom: {e}")
            self.watering_in_progress = False
    
    def sensor_changed(self, entity, attribute, old, new, kwargs):
        if not self.is_enabled():
            self.log("Cam bien thay doi, nhung app dang tat.")
            return
        self.log(f"{entity} thay doi tu {old} -> {new}. Dang tinh lai muc tuoi.")
        self.run_in(self.calculate_watering_level, 1)

    def is_enabled(self):
        if self.enable_switch:
            return self.get_state(self.enable_switch) == "on"
        return True
