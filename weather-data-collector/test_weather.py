
import unittest
import requests
import tempfile
import os
import sys

from unittest.mock import patch, Mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from weather import get_city_weather
from importlib import import_module

file_handler = import_module("file_handler")
load_cities_from_csv = file_handler.load_cities_from_csv
save_weather_to_csv = file_handler.save_weather_to_csv
from main import get_manual_cities


class WeatherCollectorTests(unittest.TestCase):

    def create_response(self, data):
        response = Mock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        response.json.return_value = data
        return response

    @patch("weather.requests.get")
    def test_valid_city(self, mock_get):

        geocoding_data = {
            "results": [{
                "name": "Kochi",
                "latitude": 9.93,
                "longitude": 76.26
            }]
        }

        weather_data = {
            "current": {
                "temperature_2m": 30.5,
                "relative_humidity_2m": 75,
                "weather_code": 2,
                "wind_speed_10m": 12.4
            }
        }

        mock_get.side_effect = [
            self.create_response(geocoding_data),
            self.create_response(weather_data)
        ]

        result = get_city_weather("Kochi")

        self.assertIsNotNone(result)
        self.assertEqual(result["City"], "Kochi")
        self.assertEqual(result["Temperature"], 30.5)
        self.assertEqual(result["Humidity"], 75)
        self.assertEqual(result["Weather"], "Partly cloudy")
        self.assertEqual(result["Wind Speed"], 12.4)

    @patch("weather.requests.get")
    def test_invalid_city(self, mock_get):

        mock_get.return_value = self.create_response({
            "results": None
        })

        result = get_city_weather("InvalidCity123")

        self.assertIsNone(result)

    @patch("weather.requests.get")
    def test_timeout(self, mock_get):

        mock_get.side_effect = requests.exceptions.Timeout

        result = get_city_weather("Kochi")

        self.assertIsNone(result)

    @patch("weather.requests.get")
    def test_http_error(self, mock_get):

        response = Mock()
        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError("Server error")
        )

        mock_get.return_value = response

        result = get_city_weather("Kochi")

        self.assertIsNone(result)

    @patch("weather.requests.get")
    def test_json_error(self, mock_get):

        response = Mock()
        response.raise_for_status.return_value = None
        response.json.side_effect = ValueError("Invalid JSON")

        mock_get.return_value = response

        result = get_city_weather("Kochi")

        self.assertIsNone(result)

    def test_csv_input(self):

        with tempfile.TemporaryDirectory() as directory:

            filename = os.path.join(directory, "cities.csv")

            with open(filename, "w", encoding="utf-8") as file:
                file.write(
                    "city\nKochi\nChennai\nBengaluru\n"
                )

            cities = load_cities_from_csv(filename)

            self.assertEqual(
                cities,
                ["Kochi", "Chennai", "Bengaluru"]
            )

    def test_csv_export(self):

        with tempfile.TemporaryDirectory() as directory:

            filename = os.path.join(
                directory, "weather_report.csv"
            )

            data = [{
                "City": "Kochi",
                "Temperature": 30.5,
                "Humidity": 75,
                "Weather": "Partly cloudy",
                "Wind Speed": 12.4
            }]

            save_weather_to_csv(data, filename)

            self.assertTrue(os.path.exists(filename))

            with open(filename, newline="", encoding="utf-8") as file:
                content = file.read()

            self.assertIn("Kochi", content)
            self.assertIn("Temperature", content)

    @patch("builtins.input", return_value="Kochi, Chennai, Bengaluru")
    def test_manual_input(self, mock_input):

        cities = get_manual_cities()

        self.assertEqual(
            cities,
            ["Kochi", "Chennai", "Bengaluru"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
