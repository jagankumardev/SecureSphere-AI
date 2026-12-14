import pandas as pd
from detector import analyse_logs

def test_repeated_failed_logins_are_high():
    rows = [{"timestamp":"t","source_ip":"10.0.0.1","event":"login","status":"failed"} for _ in range(5)]
    result = analyse_logs(pd.DataFrame(rows))
    assert result["severity"].eq("High").all()
    assert result["is_suspicious"].all()

def test_blocked_event_is_medium():
    data = pd.DataFrame([{"timestamp":"t","source_ip":"10.0.0.2","event":"firewall","status":"blocked"}])
    result = analyse_logs(data)
    assert result.iloc[0]["severity"] == "Medium"
    assert bool(result.iloc[0]["is_suspicious"])

def test_normal_event_is_low():
    data = pd.DataFrame([{"timestamp":"t","source_ip":"10.0.0.3","event":"login","status":"success"}])
    result = analyse_logs(data)
    assert result.iloc[0]["severity"] == "Low"
    assert not bool(result.iloc[0]["is_suspicious"])

def test_missing_columns_raise_error():
    try:
        analyse_logs(pd.DataFrame([{"timestamp":"t"}]))
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "Missing required columns" in str(exc)
