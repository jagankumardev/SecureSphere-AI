import pandas as pd
import plotly.express as px
import streamlit as st
from url_analyzer import analyze_url, analyze_many

st.set_page_config(page_title="PhishGuard URL Analyzer", page_icon="🛡️", layout="wide")
st.title("🛡️ PhishGuard")
st.caption("Explainable URL risk screening • Offline heuristic analysis")
st.info("This tool checks URL text only. It does not visit websites, verify reputation, or prove that a URL is safe or malicious.")

with st.sidebar:
    st.header("Analyze URLs")
    mode = st.radio("Choose input", ["Single URL", "CSV batch"])
    st.caption("For CSV upload, include a column named url.")

if mode == "Single URL":
    url = st.text_input("Enter a URL", placeholder="https://example.com/login")
    if st.button("Analyze URL", type="primary") and url.strip():
        result = analyze_url(url)
        if not result["valid"]:
            st.error(result["findings"][0])
        else:
            c1, c2 = st.columns(2)
            c1.metric("Risk score", f'{result["score"]}/100')
            c2.metric("Risk category", result["risk"])
            st.subheader("Why this result?")
            for finding in result["findings"]:
                st.write("• " + finding)
            st.caption("A low score is not a guarantee of safety.")
else:
    uploaded = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded:
        try:
            frame = pd.read_csv(uploaded)
            if "url" not in frame.columns:
                st.error("CSV must contain a column named url.")
            else:
                results = pd.DataFrame(analyze_many(frame["url"].fillna("").astype(str)))
                results["findings"] = results["findings"].apply(lambda items: " | ".join(items))
                valid = results[results["valid"]]
                a, b, c = st.columns(3)
                a.metric("URLs checked", len(results))
                b.metric("High risk", int((results["risk"] == "High").sum()))
                c.metric("Medium risk", int((results["risk"] == "Medium").sum()))
                if not valid.empty:
                    counts = valid["risk"].value_counts().rename_axis("Risk").reset_index(name="Count")
                    st.plotly_chart(px.bar(counts, x="Risk", y="Count", title="Risk category summary"), use_container_width=True)
                st.subheader("Analysis results")
                st.dataframe(results, use_container_width=True, hide_index=True)
                st.download_button("Download CSV report", results.to_csv(index=False).encode("utf-8"),
                                   file_name="phishguard_report.csv", mime="text/csv")
        except Exception as exc:
            st.error(f"Could not read the CSV: {exc}")

with st.expander("How the score works"):
    st.markdown("""
    PhishGuard uses transparent rules, not a trained machine-learning model.
    It checks HTTP, IP-address hosts, @ symbols, punycode, many subdomains,
    URL shorteners, credential/payment bait words, non-standard ports,
    and unusually long URLs.

    Low: 0–24 · Medium: 25–49 · High: 50–100

    These are educational heuristics. Always verify links through trusted
    channels and use established security protections.
    """)
