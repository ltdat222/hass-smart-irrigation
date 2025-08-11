import appdaemon.plugins.hass.hassapi as hass
import datetime

class IrrigationTimer(hass.Hass):

    def initialize(self):
        # Lắng nghe khi switch bật lên
        self.listen_state(self.start_timer, "switch.water_pump", new="on")
        self.log("🚿 IrrigationTimer App loaded!")

    def start_timer(self, entity, attribute, old, new, kwargs):
        self.log("💧 Bắt đầu tưới - theo dõi trong 3 phút")

        # Tham số
        self.duration = 180  # giây
        self.target_moisture = 70  # hoặc lấy từ input_number nếu muốn

        # Khởi động theo dõi
        self.handle = self.run_in(self.stop_irrigation, self.duration)
        self.moisture_listener = self.listen_state(self.check_moisture, "sensor.soil_moisture")

    def check_moisture(self, entity, attribute, old, new, kwargs):
        try:
            moisture = float(new)
            if moisture >= self.target_moisture:
                self.log(f"✅ Độ ẩm đạt {moisture}%, dừng tưới sớm.")
                self.turn_off("switch.water_pump")
                self.cancel_tasks()
        except (ValueError, TypeError):
            self.log("⚠️ Giá trị độ ẩm không hợp lệ.")

    def stop_irrigation(self, kwargs):
        self.log("⏳ Hết 3 phút, dừng tưới.")
        self.turn_off("switch.water_pump")
        self.cancel_tasks()

    def cancel_tasks(self):
        # Hủy timer và listener nếu còn
        if hasattr(self, "handle"):
            self.cancel_timer(self.handle)
        if hasattr(self, "moisture_listener"):
            self.cancel_listen_state(self.moisture_listener)
