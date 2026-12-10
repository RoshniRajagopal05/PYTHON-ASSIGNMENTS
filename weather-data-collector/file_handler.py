import csv


def load_cities_from_csv(filename):
    """
    Read city names from a CSV file.
    Accepts city column names regardless of case or spaces.
    """

    cities = []

    try:
        with open(filename, "r", newline="", encoding="utf-8-sig") as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:
                print("[CSV ERROR] CSV file is empty.")
                return []

            # Normalize CSV column names
            column_names = {
                name.strip().lower(): name
                for name in reader.fieldnames
                if name
            }

            if "city" not in column_names:
                print("[CSV ERROR] CSV must contain a 'city' column.")
                print(f"Available columns: {reader.fieldnames}")
                return []

            city_column = column_names["city"]

            for row in reader:

                city = (row.get(city_column) or "").strip()

                if city:
                    cities.append(city)

        print(f"\n[SUCCESS] Loaded {len(cities)} cities from CSV.")

        return cities

    except FileNotFoundError:
        print(f"[FILE ERROR] {filename} was not found.")

    except (OSError, csv.Error) as error:
        print(f"[CSV ERROR] {error}")

    return []



def save_weather_to_csv(weather_data, filename="weather_report.csv"):
    """
    Save collected weather information into a CSV file.
    """

    fieldnames = [
        "City",
        "Temperature",
        "Humidity",
        "Weather",
        "Wind Speed"
    ]

    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(weather_data)

        print(f"\n[SUCCESS] Weather report saved to {filename}")

    except (OSError, csv.Error) as error:
        print(f"[FILE ERROR] Unable to save report: {error}")
