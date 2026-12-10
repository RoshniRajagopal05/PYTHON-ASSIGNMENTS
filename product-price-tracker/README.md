# Product Price Tracker

A beginner-friendly product price tracker using Requests, BeautifulSoup and CSV.

## Features
- Accepts a product listing page URL.
- Extracts multiple product cards: ID, name, price, availability and product URL.
- Saves a timestamp with every collection.
- Compares each price with the latest CSV record for that product ID.
- Handles invalid URLs, request failures, missing product fields and parsing errors.
- Uses a local HTML fixture for repeatable testing.

## Setup

```bash
python -m venv venv
# Windows PowerShell:
venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

## Run the local fixture

Open a terminal in the project directory and start a local server:

```bash
python -m http.server 8000
```

Open a second terminal in the same project directory:

```bash
python app.py http://localhost:8000/sample_product.html
```

The program reads all product cards from the fixture and appends records to `price_history.csv`.

## Simulate price changes

1. Open `sample_product.html`.
2. Change the number inside the relevant `<span class="price">...</span>`.
3. Save the file.
4. Run the command again.

Examples for Wireless Headphones (previous price starts at 2499):
- 2199 -> Price Decreased by 300.
- 2699 -> Price Increased by 200, if the previous recorded price is 2499.
- 2499 -> Price Unchanged, if the previous recorded price is 2499.

For a clean repeatable test, restore the original `price_history.csv` before each scenario, or copy the three seed rows into a fresh CSV file and pass it with `--history`.

```bash
python app.py http://localhost:8000/sample_product.html --history test_history.csv
```

The first run against a fresh history file reports `First Record`. To compare against the supplied historical prices, use the included `price_history.csv`.

## Run automated tests

```bash
python -m unittest discover -s tests -v
```

## CSV columns

`product_id,name,price,availability,product_url,collected_at`

Product ID is the stable identifier used to compare history. Product URLs are stored as product details and may change independently.

## Important notes

- The tracker is intended for pages you are permitted to access.
- It does not bypass CAPTCHA, authentication, paywalls, rate limits or other website restrictions.
- Some commercial sites render prices with JavaScript or block automated requests. This project intentionally uses a static local fixture; site-specific selectors may need adjustment for permitted websites.
