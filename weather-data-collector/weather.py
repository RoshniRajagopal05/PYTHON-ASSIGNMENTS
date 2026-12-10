
import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

TIMEOUT = 10


# Convert WMO weather codes into readable descriptions
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}


def get_coordinates(city):
    """
    Convert a city name into latitude and longitude.
    Returns location information or None if not found.
    """

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    locations = data.get("results")

    if not locations:
        return None

    location = locations[0]

    return {
        "city": location["name"],
        "latitude": location["latitude"],
        "longitude": location["longitude"]
    }


def get_weather(latitude, longitude):
    """
    Retrieve current weather information using coordinates.
    """

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    response = requests.get(
        WEATHER_URL,
        params=params,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    current = data.get("current")

    if not isinstance(current, dict):
        raise ValueError("Current weather data is missing.")

    required_fields = [
        "temperature_2m",
        "relative_humidity_2m",
        "weather_code",
        "wind_speed_10m"
    ]

    if any(field not in current for field in required_fields):
        raise ValueError("Incomplete weather information received.")

    weather_code = current["weather_code"]

    return {
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "weather": WEATHER_CODES.get(
            weather_code, "Unknown weather condition"
        ),
        "wind_speed": current["wind_speed_10m"]
    }


def get_city_weather(city):
    """
    Collect weather information for a single city.

    Returns a dictionary on success or None on failure.
    """

    try:
        location = get_coordinates(city)

        if location is None:
            print(f"[INVALID CITY] {city} was not found.")
            return None

        weather = get_weather(
            location["latitude"],
            location["longitude"]
        )

        result = {
            "City": location["city"],
            "Temperature": weather["temperature"],
            "Humidity": weather["humidity"],
            "Weather": weather["weather"],
            "Wind Speed": weather["wind_speed"]
        }

        return result

    except requests.exceptions.Timeout:
        print(f"[TIMEOUT] Request timed out for {city}.")

    except requests.exceptions.HTTPError as error:
        print(f"[HTTP ERROR] {city}: {error}")

    except requests.exceptions.RequestException as error:
        print(f"[API ERROR] {city}: {error}")

    except (ValueError, KeyError, TypeError) as error:
        print(f"[DATA ERROR] {city}: {error}")

    return None
