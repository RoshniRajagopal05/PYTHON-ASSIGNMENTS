# Automated Website Form Submission (Playwright)

A self-contained Python + Playwright demo that submits multiple records to a local HTML registration form. It supports JSON and CSV inputs, file uploads, success/failure reporting, and one screenshot per successful record.

## Project structure

```text
website-form-automation/
├── automation.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── registrations.json
│   ├── registrations.csv
│   └── registrations_failure.json
├── fixtures/
│   └── sample_resume.pdf
├── site/
│   └── index.html
├── screenshots/             # successful submissions only
├── reports/                  # submission_report.csv is generated here
└── tests/
    └── test_automation.py
```

## 1. Install Python dependencies and browser

Python 3.10+ is recommended.

```bash
# Windows PowerShell
py -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium
```

If Chromium installation reports missing Linux system libraries, run `python -m playwright install --with-deps chromium` on a supported Linux environment.

## 2. Run the application

From the project root (with the virtual environment activated):

```bash
python automation.py
```

Use CSV input:

```bash
python automation.py --input data/registrations.csv
```

Show the browser while it runs:

```bash
python automation.py --input data/registrations.json --headed
```

Use another local port if 8765 is occupied:

```bash
python automation.py --port 9000
```

The Python process starts the local HTTP server, runs the browser automation, then shuts the server down. No separate server command is needed.

## 3. Input format

JSON must be an array of objects. CSV must have these exact headers:

`record_id,name,email,gender,course,date_of_birth,agree_terms,document`

`agree_terms` accepts `true/false`, `yes/no`, or `1/0`. The `document` value is a path relative to the project root. The included fixture is `fixtures/sample_resume.pdf`.

## 4. Output

- `screenshots/REG001.png`, etc.: one full-page screenshot for each successful submission.
- `reports/submission_report.csv`: appended result rows with `record_id,status,timestamp,error_message`.
- Failed records are reported but do not receive success screenshots.

Example report (timestamps vary):

```csv
record_id,status,timestamp,error_message
REG001,SUCCESS,2026-12-10T13:00:00+05:30,
REG002,SUCCESS,2026-12-10T13:00:02+05:30,
```

## 5. Test success and failure paths

```bash
# Two successful records
python automation.py --input data/registrations.json

# CSV input path
python automation.py --input data/registrations.csv

# Intentional failures: rejected test email and terms not accepted
python automation.py --input data/registrations_failure.json

# Unit tests for JSON/CSV parsing and boolean conversion
python -m unittest discover -s tests -v
```

The local form intentionally rejects addresses ending in `@fail.test` and displays a validation error if terms are not accepted. This provides deterministic failure cases without contacting an external service.

## Notes

- The demo uses explicit IDs/labels, waits for the form and confirmation state, and uploads files with Playwright's `set_input_files()`.
- The browser is launched headless by default. Use `--headed` to watch the process.
- The report is append-only. Move or delete `reports/submission_report.csv` before a clean run if you want a fresh report.
- This is a local testing demo. For a real website, use its documented test environment and obtain permission before automating submissions.
