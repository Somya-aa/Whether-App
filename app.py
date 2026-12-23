import os

from flask import Flask, render_template, request
import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

API_KEY = os.getenv("OPENWEATHER_API_KEY", "YOUR_API_KEY")


@app.route("/", methods=["GET", "POST"])
def home():
    weather = None
    error = ""
    city = ""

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
                    weather = {
                        "city": data.get("name", city),
                        "temp": data["main"]["temp"],
                        "feels_like": data["main"]["feels_like"],
                        "humidity": data["main"]["humidity"],
                        "wind_speed": data.get("wind", {}).get("speed", "N/A"),
                        "country": data.get("sys", {}).get("country", ""),
                    }
                else:
                    error = data.get("message", "Could not fetch weather data.").capitalize()
            except (requests.RequestException, ValueError):
                error = "Network error while fetching weather data. Please try again."

    return render_template("index.html", weather=weather, error=error, city=city)


if __name__ == "__main__":
    app.run(debug=True)