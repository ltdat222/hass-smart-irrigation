# -*- coding: utf-8 -*-
import appdaemon.plugins.hass.hassapi as hass
from datetime import datetime

class PrintTodayApp(hass.Hass):

    def initialize(self):
        self.log("PrintTodayApp work.")
        self.run_in(self.print_today, 10)  # Chạy sau 10 giây để test

    def print_today(self, kwargs):
        today = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.log(f"Today is: {today}")
