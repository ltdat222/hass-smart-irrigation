import hassapi as hass

class SmartAutoWaterPump(hass.Hass):

    def initialize(self):
        self.log("Tuoi theo nguong da hoat dong")

        self.sensor = self.args.get('sensor')
        self.switch = self.args.get('switch')
        self.enable_switch = self.args.get('enable_switch')  # input_boolean để bật tắt hệ thống

        self.threshold_on = float(self.args.get('threshold_on', 30))
        self.threshold_off = float(self.args.get('threshold_off', 70))
        self.max_duration = int(self.args.get('max_duration', 180))

        if not self.sensor or not self.switch:
            self.log("Missing sensor or switch in configuration", level="ERROR")
            return

        self.timer_handle = None
        self.moisture_listener = None
        self.pump_on_time = None

        self.listen_state(self.check_moisture, self.sensor)

    def check_moisture(self, entity, attribute, old, new, kwargs):
        if new in [None, 'unknown', 'unavailable']:
            self.log(f"Ignored invalid sensor value: {new}")
            return

        # Kiểm tra xem hệ thống đang được bật hay không
        if self.enable_switch and self.get_state(self.enable_switch) != "on":
            self.log("Che do tuoi theo cam bien da tat.")
            return

        try:
            moisture = float(new)
            self.log(f"Gia tri muc do am moi: {moisture}%")

            if moisture < self.threshold_on and self.get_state(self.switch) != "on":
                self.log(f"Do am dat duoi {self.threshold_on}%. Bat tuoi.")
                self.turn_on(self.switch)
                self.pump_on_time = self.datetime()
                self.notify("Do am thap ({}%). Bat tuoi.".format(moisture))

                self.timer_handle = self.run_in(self.stop_irrigation, self.max_duration)
                self.moisture_listener = self.listen_state(self.check_stop_condition, self.sensor)

        except ValueError:
            self.log(f"Invalid sensor value: {new}", level="ERROR")

    def check_stop_condition(self, entity, attribute, old, new, kwargs):
        if new in [None, 'unknown', 'unavailable']:
            self.log(f"Ignored invalid sensor value during stop condition: {new}")
            return

        try:
            moisture = float(new)
            if moisture >= self.threshold_off:
                self.log(f"Do am dat da toi {moisture}%. Tat tuoi som.")
                self.turn_off(self.switch)
                self.notify("Do am dat {}%. Bom nuoc tat som.".format(moisture))
                self.cancel_tasks()
        except (ValueError, TypeError):
            self.log(f"Invalid moisture value during stop condition check: {new}", level="WARNING")

    def stop_irrigation(self, kwargs):
        self.log(f"Tuoi da het thoi gian tuoi ({self.max_duration}s). Ngung tuoi.")
        self.turn_off(self.switch)
        self.notify("Đa tuoi du {} giay. Cong tac da tat.".format(self.max_duration))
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
    