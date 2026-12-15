# PhishGuard — URL Risk Analyzer

An educational Python cybersecurity project that checks URL text for common phishing indicators and explains each warning.

## Features
- Scan one URL in the Streamlit interface.
- Upload a CSV with a url column for batch analysis.
- Explainable indicators and Low, Medium, High risk bands.
- Plotly risk chart and downloadable CSV report.
- Automated Pytest tests.

## Technologies actually used
- Python 3.10+ for application and analysis logic.
- Streamlit for the web interface.
- Pandas for CSV handling and result tables.
- Plotly for the risk chart.
- Pytest for automated tests.
- urllib.parse and ipaddress from the Python standard library.

No Flask, Django, machine-learning model, or external threat-intelligence API is used.

## Run locally
Create and activate a virtual environment, then run:

    pip install -r requirements.txt
    streamlit run app.py

Windows activation: .venv\Scripts\activate
macOS/Linux activation: source .venv/bin/activate

## CSV format
Your CSV must have a column named url. Example:

    url
    https://example.com
    http://login-example.invalid/account

The app analyzes the URL text only. It does not open or visit submitted websites.

## Heuristic rules
Checks include HTTP instead of HTTPS, IP-address hosts, @ in the authority, punycode, many subdomains, URL shorteners, credential/payment bait words, unusual ports, and unusually long URLs.

Risk bands: Low (0–24), Medium (25–49), High (50–100). These are educational thresholds, not a validated phishing classifier. A high score is not proof of malicious activity, and a low score does not guarantee safety.

## Tests
    pytest -q

## Portfolio description
Built a Python URL risk analysis dashboard using Streamlit, Pandas, and Plotly. Implemented explainable phishing-indicator checks, CSV batch analysis, risk visualization, downloadable reports, and Pytest unit tests.

PhishGuard is an educational screening aid, not an antivirus product or replacement for professional security tools.
