import numpy as np

def trimf(x, a, b, c):
    return np.maximum(0, np.minimum((x - a) / (b - a + 1e-6), np.minimum((c - x) / (c - b + 1e-6), 1)))

MOISTURE_MF = {
    'dry': (0, 0, 50),
    'normal': (30, 50, 70),
    'wet': (60, 100, 100)
}

TEMP_MF = {
    'cold': (0, 0, 20),
    'mild': (15, 25, 35),
    'hot': (30, 50, 50)
}

OUTPUT_MF = {
    'low': (0, 0, 40),
    'medium': (30, 50, 70),
    'high': (60, 100, 100)
}

def fuzzy_mf(input_value, mf_config):
    return {k: trimf(input_value, *v) for k, v in mf_config.items()}

def output_mf(label, x_range):
    return trimf(x_range, *OUTPUT_MF[label])

def fuzzy_infer(moisture, temp):
    m = fuzzy_mf(moisture, MOISTURE_MF)
    t = fuzzy_mf(temp, TEMP_MF)

    # Bảng luật Mamdani (như AppDaemon)
    rule_outputs = {
        'high': max(
            min(m['dry'], t['hot']),
            min(m['dry'], t['mild']),
            min(m['normal'], t['hot'])
        ),
        'medium': max(
            min(m['dry'], t['cold']),
            min(m['normal'], t['mild'])
        ),
        'low': max(
            min(m['normal'], t['cold']),
            min(m['wet'], t['hot']),
            min(m['wet'], t['mild']),
            min(m['wet'], t['cold'])
        )
    }

    x_out = np.linspace(0, 100, 100)
    low_mf = output_mf('low', x_out)
    med_mf = output_mf('medium', x_out)
    high_mf = output_mf('high', x_out)

    # Tổng hợp Mamdani
    agg = np.fmax(
        np.fmax(np.fmin(rule_outputs['low'], low_mf),
                np.fmin(rule_outputs['medium'], med_mf)),
        np.fmin(rule_outputs['high'], high_mf)
    )

    if np.sum(agg) == 0:
        print("⚠️ Kết quả fuzzy bằng 0 → Trả về mặc định 20")
        return 20

    result = np.sum(agg * x_out) / np.sum(agg)
    return round(result, 2)

# ========================
test_values = [
    (20, 35),  # khô + nóng → nên tưới cao
    (45, 22),  # trung bình + mát → nên tưới vừa
    (85, 28),  # ẩm + hơi nóng → không tưới
    (65, 15),  # ẩm + lạnh → không tưới
    (10, 18),  # cực khô + lạnh → có thể tưới thấp
]

for idx, (moisture, temp) in enumerate(test_values):
    result = fuzzy_infer(moisture, temp)
    print(f"Test {idx+1}: Độ ẩm={moisture}%, Nhiệt độ={temp}°C → Mức tưới fuzzy: {result}%")
