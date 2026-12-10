# Multi-Website Technology Product Data Collector

A small Python application that collects product details from three local mock sources:
1. JSON API using `requests`
2. Static HTML using `BeautifulSoup`
3. JavaScript-rendered HTML using `Playwright`

Every product is normalized to this structure:

```python
{
    "product_name": "Wireless Headphones",
    "brand": "SoundMax",
    "price": 2199.0,
    "product_url": "https://example.com/headphones",
    "source": "Source 1 - JSON API"
}
```

## Requirements

- Python 3.10+
- Install Python dependencies: `pip install -r requirements.txt`
- Install Playwright Chromium: `playwright install chromium`

## Run the local mock sources

Open a terminal in the project folder:

```bash
python -m mock_sources.server
```

Keep this terminal running. The local API and pages are served at `http://127.0.0.1:8000`.

## Run the collector

Open a second terminal in the project folder:

```bash
python collector.py
```

Generated files:
- `data/products.csv` – consolidated product records
- `data/price_comparison.csv` – products matched by normalized name and brand, with price differences

## Simulate an individual source failure

```bash
python collector.py --simulate-failure api
```

The API request intentionally uses a missing endpoint. The API source should report an error, while static and dynamic collection continue and export their results.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Source endpoints

| Source | Local endpoint | Method |
|---|---|---|
| JSON API | `/api/products` | requests + JSON |
| Static HTML | `/static-products` | requests + BeautifulSoup |
| Dynamic HTML | `/dynamic-products` | Playwright |

## Notes

- Prices are normalized to numeric INR values.
- Product matching ignores case, spaces, and punctuation in product names and brands.
- The mock sources use example product URLs; they do not make purchases or contact real stores.
- CSV files are generated locally and excluded from Git by `.gitignore`.
