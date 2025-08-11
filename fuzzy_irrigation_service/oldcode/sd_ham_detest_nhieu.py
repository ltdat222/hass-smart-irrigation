import numpy as np
import logging
from functools import lru_cache

logging.basicConfig(level=logging.DEBUG)
_LOGGER = logging.getLogger(__name__)


def gaussian_mf(x, mean, sigma):
    return np.exp(-((x - mean) ** 2) / (2 * sigma ** 2))


class FuzzyWateringSensor:
    def __init__(self):
        self._state = 0

    def fuzzy_moisture(self, x):
        return {
            'dry': gaussian_mf(x, 20, 15),
            'normal': gaussian_mf(x, 55, 15),
            'wet': gaussian_mf(x, 80, 15)
        }

    def fuzzy_temp(self, x):
        return {
            'cold': gaussian_mf(x, 10, 10),
            'warm': gaussian_mf(x, 25, 10),
            'hot': gaussian_mf(x, 40, 10)
        }

    def fuzzy_output(self, x):
        return {
            'low': gaussian_mf(x, 20, 15),
            'medium': gaussian_mf(x, 50, 15),
            'high': gaussian_mf(x, 80, 15)
        }

    @lru_cache(maxsize=128)
    def fuzzy_infer(self, moisture, temp):
        m = self.fuzzy_moisture(moisture)
        t = self.fuzzy_temp(temp)

        # Áp dụng luật mờ
        rule1 = min(m['dry'], t['hot'])  # high
        rule2 = min(m['dry'], t['warm'])  # medium
        rule3 = m['wet']  # low
        rule4 = min(m['normal'], t['hot'])  # medium
        rule5 = min(m['normal'], t['cold'])  # low

        x_out = np.linspace(0, 100, 50)
        out_low = np.fmin(rule3, self.fuzzy_output(x_out)['low'])
        out_medium = np.fmin(max(rule2, rule4), self.fuzzy_output(x_out)['medium'])
        out_high = np.fmin(rule1, self.fuzzy_output(x_out)['high'])

        # Aggregation
        aggregated = np.fmax(out_low, np.fmax(out_medium, out_high))

        if np.sum(aggregated) == 0:
            _LOGGER.warning("Aggregation bằng 0, trả về giá trị mặc định 50%.")
            return 50

        # Mean of Maxima (MoM)
        max_val = np.max(aggregated)
        x_max = x_out[aggregated == max_val]
        return np.mean(x_max)

    def run_test(self, moisture, temp):
        try:
            watering = self.fuzzy_infer(moisture, temp)
            self._state = round(watering, 2)
            print(f"Fuzzy result: {self._state}% (Moisture={moisture}, Temp={temp})")
        except Exception as e:
            _LOGGER.error(f"Lỗi xử lý fuzzy: {e}")
            self._state = 0


if __name__ == "__main__":
    sensor = FuzzyWateringSensor()

    # Dữ liệu test
    test_data = [
         (10, 30),  # Độ ẩm thấp, nhiệt độ cao
        (50, 25),  # Độ ẩm trung bình, nhiệt độ trung bình
         (80, 10),  # Độ ẩm cao, nhiệt độ thấp
         (20, 40),  # Độ ẩm thấp, nhiệt độ nóng
         (60, 35),  # Độ ẩm bình thường, nhiệt độ cao
        (5, 40)
    ]

    for moisture, temp in test_data:
        sensor.run_test(moisture, temp)
