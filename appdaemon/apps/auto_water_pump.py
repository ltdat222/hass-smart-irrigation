import hassapi as hass

class SmartAutoWaterPump(hass.Hass):

    def initialize(self):
        self.log("SmartAutoWaterPump App Initialized")

        # Cấu hình
        self.sensor = self.args.get('sensor')
        self.switch = self.args.get('switch')
        self.threshold_on = float(self.args.get('threshold_on', 30))
        self.threshold_off = float(self.args.get('threshold_off', 70))
        self.max_duration = int(self.args.get('max_duration', 180))  # giây
        self.log_target = self.args.get('log_target', 'input_text.last_irrigation_time')  # Ghi nhật ký

        if not self.sensor or not self.switch:
            self.log("Missing sensor or switch in configuration", level="ERROR")
            return

        self.timer_handle = None
        self.moisture_listener = None
        self.pump_on_time = None

        # Theo dõi cảm biến độ ẩm
        self.listen_state(self.check_moisture, self.sensor)

    def check_moisture(self, entity, attribute, old, new, kwargs):
        if new in [None, 'unknown', 'unavailable']:
            self.log(f"Sensor value invalid: {new}")
            return

        try:
            moisture = float(new)
            self.log(f"New moisture reading: {moisture}%")

            if moisture < self.threshold_on and self.get_state(self.switch) != "on":
                self.turn_on(self.switch)
                self.notify(f"Độ ẩm xuống thấp ({moisture}%). Bơm nước đã bật.")
                self.log(f"Moisture < {self.threshold_on}%. Pump ON.")

                self.pump_on_time = self.datetime()
                self.set_state_log()  # Ghi thời điểm tưới

                # Hẹn giờ tắt sau max_duration giây
                self.timer_handle = self.run_in(self.stop_irrigation, self.max_duration)
                # Theo dõi độ ẩm để tắt sớm nếu đủ ẩm
                self.moisture_listener = self.listen_state(self.check_stop_condition, self.sensor)

        except ValueError:
            self.log(f"Invalid sensor value: {new}", level="ERROR")

    def check_stop_condition(self, entity, attribute, old, new, kwargs):
        if new in [None, 'unknown', 'unavailable']:
            self.log(f"Sensor value invalid during monitoring: {new}")
            return

        try:
            moisture = float(new)
            if moisture >= self.threshold_off:
                self.turn_off(self.switch)
                self.notify(f"Độ ẩm đạt {moisture}%. Bơm nước đã tắt.")
                self.log(f"Moisture ≥ {self.threshold_off}%. Pump OFF early.")
                self.cancel_tasks()
        except (ValueError, TypeError):
            self.log(f"Invalid moisture value during stop condition check: {new}", level="WARNING")

    def stop_irrigation(self, kwargs):
        self.turn_off(self.switch)
        self.notify("Hết thời gian tưới. Bơm nước đã tắt.")
        self.log(f"Max duration {self.max_duration}s reached. Pump OFF.")
        self.cancel_tasks()

    def cancel_tasks(self):
        if self.timer_handle:
            self.cancel_timer(self.timer_handle)
            self.timer_handle = None

        if self.moisture_listener:
            self.cancel_listen_state(self.moisture_listener)
            self.moisture_listener = None

    def notify(self, message):
        self.call_service("persistent_notification/create", title="Tưới tự động", message=message)

    def set_state_log(self):
        now = self.datetime().strftime("%Y-%m-%d %H:%M:%S")
        if self.entity_exists(self.log_target):
            self.set_state(self.log_target, state=now)
            self.log(f"Irrigation time logged to {self.log_target}: {now}")
        else:
            self.log(f"{self.log_target} not found. Create it as input_text to log irrigation time.")
