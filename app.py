import os

from flask import Flask, render_template, request, session
import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "weather-app-secret-key")

API_KEY = os.getenv("OPENWEATHER_API_KEY", "YOUR_API_KEY")
MAX_RECENT_CITIES = 5


@app.route("/", methods=["GET", "POST"])
def home():
    weather = None
    error = ""
    city = ""
    recent_cities = list(session.get("recent_cities", []))

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        api_key = os.getenv("OPENWEATHER_API_KEY", API_KEY)

        if not city:
            error = "Please enter a city name."
        elif not api_key or api_key == "YOUR_API_KEY":
            error = "OpenWeather API key is not configured. Set OPENWEATHER_API_KEY."
        else:
            try:
                response = requests.get(
                    "https://api.openweathermap.org/data/2.5/weather",
                    params={"q": city, "appid": api_key, "units": "metric"},
                    timeout=10,
                )
                data = response.json()

                if response.status_code == 200 and "main" in data:
                    weather_info = (data.get("weather") or [{}])[0]
                    resolved_city = data.get("name", city)
                    weather = {
                        "city": resolved_city,
                        "temp": round(data["main"]["temp"], 1),
                        "feels_like": round(data["main"]["feels_like"], 1),
                        "humidity": data["main"]["humidity"],
                        "wind_speed": data.get("wind", {}).get("speed", "N/A"),
                        "country": data.get("sys", {}).get("country", ""),
                        "description": weather_info.get("description", "").title(),
                        "icon": weather_info.get("icon", ""),
                    }
                    recent_cities = [
                        c for c in recent_cities if c.lower() != resolved_city.lower()
                    ]
                    recent_cities.insert(0, resolved_city)
                    recent_cities = recent_cities[:MAX_RECENT_CITIES]
                    session["recent_cities"] = recent_cities
                else:
                    error = data.get("message", "Could not fetch weather data.").capitalize()
            except (requests.RequestException, ValueError):
                error = "Network error while fetching weather data. Please try again."

    return render_template(
        "index.html",
        weather=weather,
        error=error,
        city=city,
        recent_cities=recent_cities,
    )


if __name__ == "__main__":
    app.run(debug=True)