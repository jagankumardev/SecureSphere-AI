# 🛡️ SecureSphere — Security Log Analysis Dashboard

A beginner-to-intermediate Python portfolio project that analyses CSV security logs, flags suspicious patterns with explainable rules, and displays an interactive dashboard.

## Features
- Upload a CSV file or explore included demo events.
- Detect repeated failed logins (5+ attempts from one source IP).
- Flag blocked/denied activity.
- Show severity metrics, charts, and a filterable event table.
- Export the analysis as a CSV report.
- Unit tests for the detection engine.

## Tech stack
Python · Streamlit · Pandas · Plotly · Pytest

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the dashboard:
   ```bash
   streamlit run app.py
   ```

## CSV format
Your CSV must contain these columns:

| timestamp | source_ip | event | status |
|---|---|---|---|
| 2026-12-14 08:01:02 | 192.0.2.10 | login | success |
| 2026-12-14 08:02:11 | 198.51.100.24 | login | failed |

## Detection rules
- **High:** 5 or more failed login events from the same source IP.
- **Medium:** an event whose status is blocked, denied, or rejected.
- **Low:** no configured rule matched.

These rules are intentionally transparent and educational. A flagged event is not proof of malicious activity. This project is not a live network monitor, antivirus, or replacement for a SIEM.

## Run tests
```bash
pytest -q
```

## Project structure
```text
securesphere-ai/
├── app.py
├── detector.py
├── reports.py
├── requirements.txt
├── README.md
├── data/
│   └── sample_logs.csv
└── tests/
    └── test_detector.py
```

## Portfolio note
Describe this honestly as a rule-based security log analysis dashboard. Explain the detection thresholds, false positives, and how you would improve it with validated datasets and a trained model.
