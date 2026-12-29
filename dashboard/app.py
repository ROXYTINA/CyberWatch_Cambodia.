"""The dashboard. It only reads the gold views and asks our model for estimates; it never changes the data."""
import altair as alt
import pandas as pd
import psycopg   # the address and password come from docker-compose.yml and .env
import requests
import streamlit as st

# One colour that gets darker as severity rises
COLOURS = {"CRITICAL": "#0e3d7e", "HIGH": "#1b64be", "MEDIUM": "#338ced", "LOW": "#84b9f3", "No published score": "#b5b5b5"}
UNCERTAIN = 0.50   # below this confidence we mark an estimate as uncertain

st.set_page_config(page_title="CyberWatch Cambodia", page_icon="🛡️", layout="wide")


@st.cache_data(ttl=300, show_spinner="Reading the database...")   # ask the database again after 5 minutes
def read(sql):
    with psycopg.connect(connect_timeout=5) as db:
        result = db.execute(sql)
        return pd.DataFrame(result.fetchall(), columns=[c.name for c in result.description])


try:
    alerts = read("SELECT * FROM gold.cambodia_alerts ORDER BY known_exploited DESC, official_score DESC NULLS LAST, cve_id")
    trend = read("SELECT * FROM gold.severity_by_month WHERE month >= '2024-01-01' ORDER BY month")
    trend["severity"] = trend.severity.replace("No official score", "No published score")   # the view uses the older words
    vendors = read("SELECT * FROM gold.top_vendors LIMIT 10")
    unscored = read("SELECT * FROM gold.unscored_vulnerabilities ORDER BY published DESC")
    updated = read("""SELECT (SELECT max(finished_at) FROM bronze.runs WHERE date_type <> 'history') AS nvd,
                             (SELECT max(fetched_at) FROM bronze.camcert_raw WHERE source = 'feed') AS camcert,
                             (SELECT max(fetched_at) FROM bronze.kev_raw) AS kev""").iloc[0]
except psycopg.Error:
    st.error("The database is not answering. Start it with: docker compose up -d. Then reload this page.")
    st.stop()

if alerts.empty or trend.empty or vendors.empty:   # a new, empty database
    read.clear()   # look again on the next reload, without waiting 5 minutes
    st.info("There is no data yet. Run the three workflows in n8n (http://localhost:5678), then reload this page.")
    st.stop()


def when(time):
    return "never" if pd.isna(time) else time.tz_convert("Asia/Phnom_Penh").strftime("%d %b %Y, %H:%M")


# ---------- Heading and main numbers ----------
st.title("CyberWatch Cambodia")
st.write("Which software vulnerabilities is Cambodia being warned about, how severe are they, and are attackers already using them?")
st.caption(f"Last updated (Phnom Penh time): NVD {when(updated.nvd)} · CamCERT {when(updated.camcert)} · CISA KEV {when(updated.kev)}")

warned = alerts.drop_duplicates("cve_id")   # count a CVE once, even if two alerts mention it
a, b, c, d = st.columns(4)
a.metric("CamCERT alerts", alerts.link.nunique())
b.metric("Vulnerabilities in those alerts", len(warned))
c.metric("Rated Critical or High", int(warned.official_severity.isin(["CRITICAL", "HIGH"]).sum()))
d.metric("Known to be used by attackers", int(warned.known_exploited.sum()))

# ---------- Cambodia alerts ----------
st.header("What Cambodia was warned about")
left, right = st.columns([3, 1], vertical_alignment="bottom")
chosen = left.multiselect("Alert", sorted(alerts.title.unique(), reverse=True), placeholder="All alerts")
only_exploited = right.toggle("Only those used by attackers")
table = alerts
if chosen:
    table = table[table.title.isin(chosen)]
if only_exploited:
    table = table[table.known_exploited]
st.dataframe(
    pd.DataFrame({
        "Vulnerability": "https://nvd.nist.gov/vuln/detail/" + table.cve_id,
        "Published severity": table.official_severity.fillna("Not scored"),
        "Score": table.official_score.astype(float),
        "AI estimate": [f"{e} ({p:.0%}{', uncertain' if p < UNCERTAIN else ''})" if e else "Not needed" if s else "None yet"
                        for e, p, s in zip(table.ai_estimate, table.ai_confidence, table.official_severity)],
        "Used by attackers": table.known_exploited.map({True: "⚠️ Yes", False: "Not known"}),
        "Alert date": table.alert_date.dt.date,
        "CamCERT alert": table.title,
        "Read the alert": table.link,
    }),
    hide_index=True, width="stretch",
    column_config={
        "Vulnerability": st.column_config.LinkColumn(display_text=r"(CVE-.*)$"),
        "Score": st.column_config.NumberColumn(format="%.1f", help="From 0 to 10"),
        "Read the alert": st.column_config.LinkColumn(display_text="camcert.gov.kh"),
    })
st.caption("**Severity** is how bad it could be. **Used by attackers** means it is on the CISA KEV list. That list covers the whole world: "
           "it does not prove an attack in Cambodia. Alerts: CamCERT (camcert.gov.kh).")

# ---------- Severity trend ----------
st.header("Severity trend")
bars = trend[trend.severity.isin(COLOURS)].assign(
    month=lambda t: pd.to_datetime(t.month), order=lambda t: t.severity.map(list(COLOURS).index))
st.altair_chart(
    alt.Chart(bars).mark_bar(stroke="white", strokeWidth=1).encode(
        x=alt.X("yearmonth(month):O", title=None, axis=alt.Axis(format="%b %Y", labelAngle=-45)),
        y=alt.Y("vulnerabilities:Q", title="Vulnerabilities published"),
        color=alt.Color("severity:N", title="Published severity", scale=alt.Scale(domain=list(COLOURS), range=list(COLOURS.values())),
                        legend=alt.Legend(orient="top", columns=3)),
        order="order:Q",   # CRITICAL at the bottom, so its change is easy to see
        tooltip=[alt.Tooltip("yearmonth(month):O", title="Month", format="%B %Y"), alt.Tooltip("severity:N", title="Severity"),
                 alt.Tooltip("vulnerabilities:Q", title="Vulnerabilities", format=",")],
    ).properties(height=380), width="stretch")
st.caption("All vulnerabilities worldwide, by the month NVD published them. The current month is not complete yet.")
with st.expander("Show the numbers"):
    numbers = trend.pivot(index="month", columns="severity", values="vulnerabilities").fillna(0).astype(int)
    st.dataframe(numbers.reindex(columns=[*COLOURS, "NONE"], fill_value=0).sort_index(ascending=False), width="stretch")
    st.caption("NONE means a published score of 0. These few records are not in the chart.")

# ---------- Top vendors ----------
st.header("Vendors with the most new vulnerabilities")
base = alt.Chart(vendors).encode(
    y=alt.Y("vendor:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
    x=alt.X("vulnerabilities:Q", title="Vulnerabilities published in the last 30 days", axis=alt.Axis(tickCount=6)),
    tooltip=[alt.Tooltip("vendor:N", title="Vendor"), alt.Tooltip("vulnerabilities:Q", title="Total", format=","),
             alt.Tooltip("critical:Q", title="Critical"), alt.Tooltip("high:Q", title="High"),
             alt.Tooltip("known_exploited:Q", title="Used by attackers")])
st.altair_chart((base.mark_bar(color=COLOURS["HIGH"], size=18, cornerRadiusEnd=4)
                 + base.mark_text(align="left", dx=5).encode(text=alt.Text("vulnerabilities:Q", format=","))
                 ).properties(height=340), width="stretch")
st.caption("A long bar does not mean unsafe products: some vendors report every small fix.")
with st.expander("Show the numbers"):
    st.dataframe(vendors.rename(columns={
        "vendor": "Vendor", "vulnerabilities": "Total", "critical": "Critical", "high": "High",
        "ai_high_or_critical": "High or Critical (AI estimate, no published score)", "known_exploited": "Used by attackers"}),
        hide_index=True, width="stretch")

# ---------- Unscored list ----------
st.header("Not scored by anyone yet")
st.write(f"{len(unscored):,} vulnerabilities have no published score. Our AI model estimates them so the worst can be checked first.")
level = st.segmented_control("AI estimate", ["CRITICAL", "HIGH", "MEDIUM", "LOW"], default="CRITICAL")
shown = unscored[unscored.ai_estimate == level] if level else unscored
st.caption(f"Newest {min(len(shown), 200)} of {len(shown):,}")
shown = shown.head(200)
st.dataframe(
    pd.DataFrame({
        "Vulnerability": "https://nvd.nist.gov/vuln/detail/" + shown.cve_id,
        "AI estimate": shown.ai_estimate.fillna("None yet"),
        "Confidence": shown.ai_confidence.astype(float) * 100,
        "Note": (shown.ai_confidence < UNCERTAIN).map({True: "uncertain", False: ""}),
        "Published": shown.published.dt.date,
        "Description": shown.description,
    }),
    hide_index=True, width="stretch",
    column_config={"Vulnerability": st.column_config.LinkColumn(display_text=r"(CVE-.*)$"),
                   "Confidence": st.column_config.NumberColumn(format="%.0f%%"),
                   "Description": st.column_config.TextColumn(width="large")})

# ---------- Live estimate ----------
st.header("Try the AI model")
with st.form("estimate"):
    text = st.text_area("Paste a vulnerability description in English", height=120, max_chars=4000,
                        placeholder="Example: A remote attacker without an account can run any command on the server.")
    asked = st.form_submit_button("Estimate severity", type="primary")
if asked and len(text.strip()) < 20:
    st.warning("Please paste a longer description (at least 20 characters).")
elif asked:
    try:
        reply = requests.post("http://model:8000/predict", json={"text": " ".join(text.split())}, timeout=30)
        reply.raise_for_status()
        chances = reply.json()
    except requests.RequestException:
        st.error("The AI model is not answering. It needs about a minute after starting. Then try again.")
    else:
        best = max(chances, key=chances.get)
        st.subheader(f"AI estimate: {best}")
        st.write(f"Confidence: {chances[best]:.0%}" + (" · **uncertain**, please check it by hand" if chances[best] < UNCERTAIN else ""))
        for name in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            st.progress(chances[name], text=f"{name} {chances[name]:.0%}")
st.caption("This is an estimate from our fine-tuned DistilBERT model, not an official score. On test records it was right 60% of the time, "
           "and it is weak on LOW. It answers even if the text is not about a vulnerability.")

st.divider()
st.caption("This product uses data from the NVD API but is not endorsed or certified by the NVD. "
           "Sources: NVD, CamCERT (camcert.gov.kh) and the CISA Known Exploited Vulnerabilities list.")
