import requests

def get_weather():
    url = "https://api.openweathermap.org/data/2.5/weather"
    api_key = "0a08f66f39233180cafa3eeeca93f13b"
    params = {
        "q": "Long Xuyen",
        "appid": api_key,
        "units": "metric",  # Đơn vị độ C
        "lang": "vi"        # Ngôn ngữ tiếng Việt
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()
        temp = data['main']['temp']
        weather = data['weather'][0]['description']
        city = data['name']
        print(f"Thời tiết tại {city}: {weather}, {temp}°C")
    else:
        print(f"Lỗi {response.status_code}: {response.text}")

get_weather()
