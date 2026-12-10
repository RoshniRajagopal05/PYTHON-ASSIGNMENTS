# Website Login and Data Extraction Automation

A Python Playwright application that logs into a website,
extracts authenticated dashboard data and exports it to CSV.

## Technologies

- Python
- Playwright
- Flask
- python-dotenv
- CSV
- unittest

## Features

- Secure environment-based credentials
- Automated website login
- Authentication verification
- Dashboard data extraction
- CSV export
- Invalid credential handling
- Session expiration handling
- Browser session persistence
- Logout functionality

## Installation

pip install -r requirements.txt

playwright install chromium

## Run mock website

python -m mock_website.server

## Run automation

python main.py

## Run tests

python -m unittest discover -s tests -v