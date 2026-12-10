# Automated Form Validation Tester

A small data-driven QA automation project using Python and Playwright. It tests a local registration form, verifies successful and blocked submissions, and writes CSV and HTML reports. No pytest or other test framework is used.

## Project structure

```text
automated-form-validation-tester/
├── app/
│   └── registration.html
├── data/
│   └── test_cases.json
├── reports/
│   └── screenshots/
│       └── .gitkeep
├── test_runner.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10+
- Chromium browser supported by the installed Playwright version

## Install and run (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
python test_runner.py
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate the environment again.

## Run (macOS / Linux)

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python test_runner.py
```

The test runner loads the local `app/registration.html` content into the Playwright page, so a separate local web server is not required.

## Test behavior

- `expected_outcome=PASS`: registration must succeed and no validation messages may be visible.
- `expected_outcome=FAIL_VALIDATION`: one or more validation messages must appear, and the form must not be marked successful.
- `execution_status=PASS`: the application behaved as expected. This includes negative test cases where validation correctly blocks submission.
- `execution_status=FAIL`: an assertion, test-data, or execution error occurred. A screenshot is captured when possible.

## Generated reports

After execution:

- `reports/test_results.csv` — one row per test case.
- `reports/test_report.html` — summary and detailed results, with links to failure screenshots.
- `reports/screenshots/` — screenshots captured for tests whose execution status is FAIL.

Generated reports and screenshots are ignored by Git so each run does not create noisy commits. The `reports/screenshots/.gitkeep` file preserves the directory in Git.
