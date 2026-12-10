
from weather import get_city_weather
from display import display_weather_table
from importlib import import_module

if __package__:
    file_handler = import_module(".file_handler", package=__package__)
else:
    file_handler = import_module("file_handler")

load_cities_from_csv = file_handler.load_cities_from_csv
save_weather_to_csv = file_handler.save_weather_to_csv


def get_manual_cities():
    """
    Accept multiple city names separated by commas.
    """

    user_input = input(
        "\nEnter city names separated by commas: "
    )

    cities = [
        city.strip()
        for city in user_input.split(",")
        if city.strip()
    ]

    return cities


def collect_weather(cities):
    """
    Collect weather information for multiple cities.
    """

    weather_data = []

    for city in cities:

        print(f"\nFetching weather for {city}...")

        result = get_city_weather(city)

        if result is not None:
            weather_data.append(result)

    return weather_data


def main():

    print("=" * 45)
    print("       WEATHER DATA COLLECTOR")
    print("=" * 45)

    print("\n1. Enter cities manually")
    print("2. Load cities from CSV")

    choice = input("\nChoose an option (1/2): ").strip()

    if choice == "1":
        cities = get_manual_cities()

    elif choice == "2":
        filename = input(
            "\nEnter CSV filename (default: cities.csv): "
        ).strip()

        if not filename:
            filename = "cities.csv"

        cities = load_cities_from_csv(filename)

    else:
        print("\nInvalid option. Please select 1 or 2.")
        return

    if not cities:
        print("\nNo valid city names provided.")
        return

    print(f"\nTotal cities to process: {len(cities)}")

    weather_data = collect_weather(cities)

    display_weather_table(weather_data)

    save_weather_to_csv(weather_data)

    print("\nWeather collection completed.")
    print(f"Successful records: {len(weather_data)}")
    print(f"Failed records: {len(cities) - len(weather_data)}")


if __name__ == "__main__":
    main()
