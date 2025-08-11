import requests
from datetime import datetime
# Code này đang bị lỗi
def get_hourly_forecast():
    api_key = "0a08f66f39233180cafa3eeeca93f13b"
    lat = 10.3864   # Vĩ độ của Long Xuyên
    lon = 105.4352  # Kinh độ của Long Xuyên

    url = "https://api.openweathermap.org/data/2.5/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "exclude": "current,minutely,daily,alerts",
        "units": "metric",
        "lang": "vi"
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()
        hourly_data = data.get("hourly", [])[:6]  # Lấy 12 giờ tiếp theo

        print("Dự báo thời tiết 12 giờ tới tại Long Xuyên:\n")
        for hour in hourly_data:
            time = datetime.fromtimestamp(hour['dt']).strftime('%H:%M')
            temp = hour['temp']
            weather = hour['weather'][0]['description']
            print(f"{time}: {weather}, {temp:.1f}°C")
    else:
        print(f"Lỗi {response.status_code}: {response.text}")

get_hourly_forecast()
