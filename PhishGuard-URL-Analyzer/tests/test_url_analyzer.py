from url_analyzer import analyze_url, analyze_many


def test_https_example_has_no_warning_indicators():
    result = analyze_url("https://example.com")
    assert result["valid"] is True
    assert result["risk"] == "Low"
    assert result["score"] == 0


def test_http_and_ip_host_raise_score():
    result = analyze_url("http://192.0.2.5/login")
    assert result["score"] >= 40
    assert result["risk"] == "Medium"


def test_punycode_is_flagged():
    result = analyze_url("https://xn--example-ova.com")
    assert any("punycode" in item.lower() for item in result["findings"])


def test_empty_input_is_invalid():
    assert analyze_url(" ")["valid"] is False


def test_batch_analysis_returns_one_result_per_url():
    results = analyze_many(["https://example.com", ""])
    assert len(results) == 2
    assert results[0]["valid"] is True
    assert results[1]["valid"] is False
