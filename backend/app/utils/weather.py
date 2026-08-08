
import requests
import os
from dotenv import load_dotenv

# 🔥 Load env variables
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather(city: str):
    if not API_KEY:
        return {"error": "API key not configured"}

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={API_KEY}&units=metric"

    try:
        resp = requests.get(url)
        data = resp.json()

        if resp.status_code != 200:
            return {"error": data.get("message", "City not found")}

        return {
            "temp": data["main"]["temp"],
            "humidity": data["main"]["humidity"]
        }

    except Exception as e:
        print("Weather exception:", e)
        return {"error": "Weather service unavailable"}