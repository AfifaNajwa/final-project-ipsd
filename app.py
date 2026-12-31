from datetime import datetime, time, timedelta, timezone

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from supabase import create_client

# Sesuaikan dengan skema buatan Role 2 (kiri: nama di app, kanan: nama di Supabase)
TABLE = "earthquake_events"
COLS = {
    "event_id": "event_id",
    "event_time": "time_utc",   # timestamptz, UTC
    "magnitude": "magnitude",
    "depth_km": "depth_km",
    "latitude": "latitude",
    "longitude": "longitude",
    "place": "place",
}
COLORS = {"Dangkal (<70 km)": "#D1495B", "Menengah (70–300 km)": "#EDAE49",
          "Dalam (≥300 km)": "#00798C"}

st.set_page_config(page_title="Dashboard Gempa", layout="wide")


def secret(name):
    try:
        return st.secrets[name]
    except (KeyError, FileNotFoundError):
        return None


@st.cache_data(ttl=300, show_spinner="Mengambil data...")
def load_data(url, key, start, end):
    """Ambil semua baris pada rentang [start, end] UTC, per 1000 baris."""
    client = create_client(url, key)
    lo = datetime.combine(start, time.min, timezone.utc).isoformat()
    hi = datetime.combine(end + timedelta(days=1), time.min, timezone.utc).isoformat()
    rows, step = [], 1000
    while True:
        batch = (client.table(TABLE).select(",".join(COLS.values()))
                 .gte(COLS["event_time"], lo).lt(COLS["event_time"], hi)
                 .order(COLS["event_time"]).order(COLS["event_id"])
                 .range(len(rows), len(rows) + step - 1).execute().data)
        rows += batch
        if len(batch) < step:
            break
    df = pd.DataFrame(rows, columns=list(COLS.values()))
    return df.rename(columns={v: k for k, v in COLS.items()})


def demo_data(start, end):
    rng = np.random.default_rng(42)
    n = 400
    begin = pd.Timestamp(start, tz="UTC")
    seconds = ((end - start).days + 1) * 86400
    return pd.DataFrame({
        "event_id": [f"demo{i}" for i in range(n)],
        "event_time": begin + pd.to_timedelta(rng.integers(0, seconds, n), unit="s"),
        "magnitude": np.round(2.5 + rng.exponential(0.8, n), 1),
        "depth_km": np.round(rng.gamma(1.5, 60, n), 1),
        "latitude": rng.uniform(-10, 5, n),
        "longitude": rng.uniform(95, 140, n),
        "place": rng.choice(["Java", "Sumatra", "Sulawesi", "Maluku", "Papua"], n),
    })


st.title("Dashboard gempa bumi")

today = datetime.now(timezone.utc).date()
st.sidebar.header("Filter")
picked = st.sidebar.date_input("Rentang tanggal (UTC)",
                               (today - timedelta(days=30), today))
if len(picked) != 2:
    st.info("Pilih tanggal akhir untuk menampilkan data.")
    st.stop()
start, end = picked

url, key = secret("SUPABASE_URL"), secret("SUPABASE_KEY")
if url and key:
    try:
        df = load_data(url, key, start, end)
    except Exception as exc:
        st.error(f"Gagal membaca Supabase. Cek Secrets, nama tabel/kolom, dan policy. Detail: {exc}")
        st.stop()
else:
    st.warning("Mode demo: data di bawah ini acak, bukan data gempa asli. "
               "Isi SUPABASE_URL dan SUPABASE_KEY di Secrets.")
    df = demo_data(start, end)

if st.sidebar.button("Muat ulang data"):
    load_data.clear()
    st.rerun()

if df.empty:
    st.info("Tidak ada data pada rentang ini. Perlebar rentang tanggal.")
    st.stop()

df["event_time"] = pd.to_datetime(df["event_time"], utc=True, format="ISO8601")
for c in ["magnitude", "depth_km", "latitude", "longitude"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["place"] = df["place"].fillna("Tidak diketahui")

mag_min = float(np.floor(df["magnitude"].min()))
mag_max = float(np.ceil(df["magnitude"].max()))
if mag_max == mag_min:
    mag_max += 1
mag = st.sidebar.slider("Magnitudo", mag_min, mag_max, (mag_min, mag_max), 0.1)
classes = st.sidebar.multiselect("Kedalaman", list(COLORS), default=list(COLORS))
query = st.sidebar.text_input("Cari lokasi")

df["depth_class"] = pd.cut(df["depth_km"], [-np.inf, 70, 300, np.inf],
                           labels=list(COLORS), right=False).astype(str)
f = df[df["magnitude"].between(*mag) & df["depth_class"].isin(classes)
       & df["place"].str.contains(query, case=False, regex=False)]
if f.empty:
    st.info("Tidak ada gempa yang cocok. Longgarkan filter di samping.")
    st.stop()

a, b, c, d = st.columns(4)
a.metric("Jumlah gempa", f"{len(f):,}")
b.metric("Magnitudo terbesar", f"{f['magnitude'].max():.1f}")
c.metric("Magnitudo rata-rata", f"{f['magnitude'].mean():.2f}")
d.metric("Median kedalaman", f"{f['depth_km'].median():.0f} km")

st.subheader("Peta episenter")
m = f.dropna(subset=["latitude", "longitude"]).copy()
m["ukuran"] = m["magnitude"].clip(lower=0.1) ** 2
fig = px.scatter_map(m, lat="latitude", lon="longitude", size="ukuran",
                     color="depth_class", color_discrete_map=COLORS, size_max=18,
                     hover_name="place", zoom=2, height=500,
                     hover_data={"magnitude": True, "depth_km": True, "ukuran": False,
                                 "latitude": False, "longitude": False},
                     labels={"depth_class": "Kedalaman"}, map_style="carto-positron")
fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
st.plotly_chart(fig)

left, right = st.columns(2)
daily = (f.set_index("event_time").resample("D").size()
         .reindex(pd.date_range(start, end, tz="UTC"), fill_value=0))
left.subheader("Gempa per hari (UTC)")
left.plotly_chart(px.bar(x=daily.index, y=daily.values,
                         labels={"x": "Tanggal", "y": "Jumlah"}))
right.subheader("Sebaran magnitudo")
right.plotly_chart(px.histogram(f, x="magnitude", nbins=30,
                                labels={"magnitude": "Magnitudo"}))

left, right = st.columns(2)
left.subheader("Kedalaman dan magnitudo")
left.plotly_chart(px.scatter(f, x="magnitude", y="depth_km", color="depth_class",
                             color_discrete_map=COLORS,
                             labels={"magnitude": "Magnitudo", "depth_km": "Kedalaman (km)",
                                     "depth_class": "Kelas"}
                             ).update_yaxes(autorange="reversed"))
top = f["place"].value_counts().head(10).sort_values()
right.subheader("10 lokasi tersering")
right.plotly_chart(px.bar(x=top.values, y=top.index, orientation="h",
                          labels={"x": "Jumlah", "y": ""}))

st.subheader("Data gempa")
table = f.drop(columns="depth_class").sort_values("event_time", ascending=False)
st.dataframe(table, hide_index=True)
st.download_button("Unduh CSV", table.to_csv(index=False), "gempa.csv", "text/csv")
