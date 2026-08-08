import requests

API_KEY = "9e220da103614936dbb279e356e2b0c4"

def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={API_KEY}&units=metric"
    
    try:
        response = requests.get(url)
        data = response.json()

        print(data)  # 👈 DEBUG (important)

        if response.status_code != 200:
            return {"error": data.get("message", "City not found")}

        return {
            "temp": data["main"]["temp"],
            "humidity": data["main"]["humidity"]
        }

    except Exception as e:
        return {"error": str(e)}