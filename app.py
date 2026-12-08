import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Trial operations explorer", layout="wide")

@st.cache_data
def load():
    df = pd.read_csv("trials.csv")
    start = pd.to_datetime(df["start_date"], errors="coerce")
    end = pd.to_datetime(df["completion_date"], errors="coerce")
    df["start_year"] = start.dt.year
    df["duration_months"] = ((end - start).dt.days / 30.44).round(1)
    df.loc[df["duration_months"] < 0, "duration_months"] = None
    return df

df = load()
con = sqlite3.connect(":memory:", check_same_thread=False)
df.to_sql("trials", con, index=False, if_exists="replace")

def q(sql, params):
    return pd.read_sql(sql, con, params=params)

st.title("Clinical trial operations explorer")
st.caption(
    "Source: ClinicalTrials.gov API v2. Up to 500 studies per therapeutic area, "
    "taken in relevance order, so this is a demonstration sample and not representative of all trials."
)

areas = sorted(df["area"].unique())
classes = sorted(df["sponsor_class"].dropna().unique())
y0, y1 = int(df["start_year"].min()), int(df["start_year"].max())

with st.sidebar:
    st.header("Filters")
    sel_areas = st.multiselect("Therapeutic area", areas, default=areas)
    sel_classes = st.multiselect("Sponsor class", classes, default=classes)
    years = st.slider("Start year", y0, y1, (y0, y1))

if not sel_areas or not sel_classes:
    st.warning("Select at least one area and one sponsor class.")
    st.stop()

where = (
    f"area IN ({','.join('?' * len(sel_areas))}) "
    f"AND sponsor_class IN ({','.join('?' * len(sel_classes))}) "
    "AND start_year BETWEEN ? AND ?"
)
params = [*sel_areas, *sel_classes, years[0], years[1]]

kpi = q(f"""
    SELECT COUNT(*) AS trials,
           ROUND(AVG(enrolment)) AS avg_enrolment,
           ROUND(100.0 * SUM(status IN ('TERMINATED','WITHDRAWN'))
                 / NULLIF(SUM(status IN ('COMPLETED','TERMINATED','WITHDRAWN')), 0), 1) AS pct_stopped
    FROM trials WHERE {where}""", params).iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric("Trials in view", int(kpi["trials"]))
c2.metric("Average enrolment", "-" if pd.isna(kpi["avg_enrolment"]) else int(kpi["avg_enrolment"]))
c3.metric("Stopped early (of closed trials)", "-" if pd.isna(kpi["pct_stopped"]) else f"{kpi['pct_stopped']}%")

left, right = st.columns(2)

with left:
    st.subheader("Trial status by area")
    s = q(f"SELECT area, status, COUNT(*) AS n FROM trials WHERE {where} GROUP BY area, status", params)
    if not s.empty:
        st.bar_chart(s.pivot(index="area", columns="status", values="n").fillna(0))

with right:
    st.subheader("Early stopping rate by area (%)")
    t = q(f"""
        SELECT area,
               ROUND(100.0 * SUM(status IN ('TERMINATED','WITHDRAWN')) / COUNT(*), 1) AS pct_stopped
        FROM trials
        WHERE {where} AND status IN ('COMPLETED','TERMINATED','WITHDRAWN')
        GROUP BY area""", params)
    if not t.empty:
        st.bar_chart(t.set_index("area"))

st.subheader("Average duration of completed trials by phase")
d = q(f"""
    SELECT phase, COUNT(*) AS n, ROUND(AVG(duration_months), 1) AS avg_months
    FROM trials
    WHERE {where} AND status = 'COMPLETED' AND duration_months IS NOT NULL
    GROUP BY phase HAVING COUNT(*) >= 5
    ORDER BY avg_months DESC""", params)
st.dataframe(d, use_container_width=True)

st.subheader("Most common recorded stop reasons")
w = q(f"""
    SELECT why_stopped, COUNT(*) AS n FROM trials
    WHERE {where} AND why_stopped IS NOT NULL
    GROUP BY why_stopped ORDER BY n DESC LIMIT 10""", params)
st.dataframe(w, use_container_width=True)
