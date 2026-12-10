
# Automated File Downloader

A Python automation application that downloads multiple files
from URLs provided through CSV or TXT files.

## Features

- Multiple URL downloading
- CSV and TXT input support
- Streamed downloads using Requests
- Chunk-based downloading
- Automatic file extension detection
- Meaningful filename generation
- Duplicate file prevention
- Invalid URL handling
- HTTP error handling
- Configurable retry mechanism
- Download size validation
- CSV download report generation
- Local HTTP testing server

## Technologies

- Python
- Requests
- CSV
- HTTP Server
- Unittest

## Project Setup

Clone the repository and navigate to the project directory.

Install dependencies:

```bash
pip install -r requirements.txt
```

## Start Local Test Server

```bash
python test_server.py
```

The server generates sample PDF, CSV and TXT files.

## Run Downloader

```bash
python downloader.py
```

## Input Files

Supported formats:

- CSV: url, filename
- TXT: one URL per line

Sample input:

```csv
url,filename
http://127.0.0.1:8000/sample.pdf,annual_report.pdf
http://127.0.0.1:8000/sample.csv,research_data.csv
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## Output

Downloaded files are stored in:

```text
Downloads/
```

Download reports are generated in:

```text
reports/download_report.csv
```

## Retry Configuration

Configure the maximum retry count in downloader.py:

```python
MAX_RETRIES = 3
```

## Download Report

The report includes:

- URL
- Filename
- Download status
- File size
- Timestamp
- Error information

## License

This project is created for educational purposes.
