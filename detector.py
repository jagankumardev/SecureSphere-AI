import pandas as pd

REQUIRED = {"timestamp", "source_ip", "event", "status"}

SAMPLE_LOGS = [
    {"timestamp":"2026-12-14 08:01:02","source_ip":"192.0.2.10","event":"login","status":"success"},
    {"timestamp":"2026-12-14 08:02:11","source_ip":"198.51.100.24","event":"login","status":"failed"},
    {"timestamp":"2026-12-14 08:02:19","source_ip":"198.51.100.24","event":"login","status":"failed"},
    {"timestamp":"2026-12-14 08:02:27","source_ip":"198.51.100.24","event":"login","status":"failed"},
    {"timestamp":"2026-12-14 08:02:35","source_ip":"198.51.100.24","event":"login","status":"failed"},
    {"timestamp":"2026-12-14 08:02:43","source_ip":"198.51.100.24","event":"login","status":"failed"},
    {"timestamp":"2026-12-14 08:04:00","source_ip":"203.0.113.7","event":"firewall","status":"blocked"},
    {"timestamp":"2026-12-14 08:05:12","source_ip":"192.0.2.10","event":"file_access","status":"success"},
    {"timestamp":"2026-12-14 08:07:33","source_ip":"203.0.113.8","event":"login","status":"success"},
]

def analyse_logs(data: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of log data with explainable security flags."""
    if not isinstance(data, pd.DataFrame):
        data = pd.DataFrame(data)
    missing = REQUIRED - set(data.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    result = data.copy()
    for col in REQUIRED:
        result[col] = result[col].fillna("").astype(str)
    result["status_normalized"] = result["status"].str.strip().str.lower()
    failed = result["status_normalized"].isin({"failed", "failure", "unauthorized"})
    failed_counts = result.loc[failed].groupby("source_ip")["source_ip"].transform("count")
    result["failed_logins_from_ip"] = 0
    result.loc[failed, "failed_logins_from_ip"] = failed_counts.astype(int).values

    repeated = failed & (result["failed_logins_from_ip"] >= 5) & result["event"].str.lower().str.contains("login", na=False)
    blocked = result["status_normalized"].isin({"blocked", "denied", "rejected"})
    result["is_suspicious"] = repeated | blocked
    result["severity"] = "Low"
    result.loc[blocked, "severity"] = "Medium"
    result.loc[repeated, "severity"] = "High"
    result["reason"] = "No configured rule matched"
    result.loc[blocked, "reason"] = "Blocked or denied activity"
    result.loc[repeated, "reason"] = "5 or more failed login attempts from the same IP"
    return result.drop(columns=["status_normalized"])
