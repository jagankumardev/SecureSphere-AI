import io
import pandas as pd
import streamlit as st
import plotly.express as px
from detector import analyse_logs, SAMPLE_LOGS
from reports import make_csv_report

st.set_page_config(page_title="SecureSphere AI", page_icon="🛡️", layout="wide")
st.markdown("""
<style>
.main {background: #0b1220;}
[data-testid="stMetric"] {background:#111c2f;padding:16px;border:1px solid #253650;border-radius:12px;}
div[data-testid="stFileUploader"] {border:1px dashed #466080;border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("🛡️ SecureSphere")
st.caption("Security log analysis • Explainable rule-based threat detection")
st.info("Demo project: analyses uploaded or sample logs using transparent rules. It does not monitor networks or replace professional security tools.")

with st.sidebar:
    st.header("Data source")
    uploaded = st.file_uploader("Upload a CSV log file", type=["csv"])
    st.caption("Expected columns: timestamp, source_ip, event, status")
    use_sample = st.toggle("Use included demo data", value=uploaded is None)

try:
    if uploaded is not None:
        raw = pd.read_csv(uploaded)
    elif use_sample:
        raw = pd.DataFrame(SAMPLE_LOGS)
    else:
        st.warning("Upload a CSV file or enable demo data.")
        st.stop()
    findings = analyse_logs(raw)
except Exception as exc:
    st.error(f"Could not analyse this file: {exc}")
    st.stop()

total = len(findings)
high = int((findings["severity"] == "High").sum())
medium = int((findings["severity"] == "Medium").sum())
suspicious = int(findings["is_suspicious"].sum())

c1,c2,c3,c4 = st.columns(4)
c1.metric("Events analysed", f"{total:,}")
c2.metric("Suspicious events", f"{suspicious:,}")
c3.metric("High severity", f"{high:,}")
c4.metric("Medium severity", f"{medium:,}")

st.subheader("Threat overview")
left,right = st.columns(2)
with left:
    counts = findings["severity"].value_counts().reindex(["High","Medium","Low"], fill_value=0).reset_index()
    counts.columns = ["Severity","Count"]
    st.plotly_chart(px.pie(counts, names="Severity", values="Count", hole=.55,
                           title="Severity distribution"), use_container_width=True)
with right:
    by_rule = findings[findings["is_suspicious"]]["reason"].value_counts().reset_index()
    by_rule.columns = ["Detection rule","Events"]
    if len(by_rule):
        st.plotly_chart(px.bar(by_rule, x="Events", y="Detection rule", orientation="h",
                               title="Why events were flagged"), use_container_width=True)
    else:
        st.success("No suspicious events detected in this dataset.")

st.subheader("Detection results")
severity_filter = st.multiselect("Filter severity", ["High","Medium","Low"],
                                 default=["High","Medium","Low"])
view = findings[findings["severity"].isin(severity_filter)]
st.dataframe(view, use_container_width=True, hide_index=True)

csv_bytes = make_csv_report(findings)
st.download_button("⬇️ Download analysis report (CSV)", data=csv_bytes,
                   file_name="securesphere_report.csv", mime="text/csv")

with st.expander("Detection logic & limitations"):
    st.markdown("""
    - **Repeated failed logins:** flags source IPs with at least 5 failed-login events.
    - **Blocked / denied events:** flags events explicitly marked blocked or denied.
    - **Severity:** High for repeated failures, Medium for blocked/denied events, otherwise Low.
    - This is a learning/demo rule engine. Results are indicators for human review, not proof of an attack.
    """)
