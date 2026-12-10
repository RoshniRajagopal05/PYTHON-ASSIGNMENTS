
def display_weather_table(weather_data):

    if not weather_data:
        print("\nNo weather information available.")
        return

    columns = [
        "City",
        "Temperature",
        "Humidity",
        "Weather",
        "Wind Speed"
    ]

    # Convert values into readable strings
    rows = []

    for item in weather_data:
        rows.append([
            str(item["City"]),
            f'{item["Temperature"]} °C',
            f'{item["Humidity"]} %',
            str(item["Weather"]),
            f'{item["Wind Speed"]} km/h'
        ])

    # Calculate the width of each column
    widths = []

    for index, column in enumerate(columns):
        maximum = max(
            len(column),
            max(len(row[index]) for row in rows)
        )
        widths.append(maximum)

    # Create horizontal separator
    separator = "+".join(
        "-" * (width + 2) for width in widths
    )

    print("\nWEATHER REPORT")
    print(separator)

    # Display headers
    header = " | ".join(
        column.ljust(widths[index])
        for index, column in enumerate(columns)
    )

    print(header)
    print(separator)

    # Display records
    for row in rows:
        formatted_row = " | ".join(
            row[index].ljust(widths[index])
            for index in range(len(columns))
        )

        print(formatted_row)

    print(separator)
