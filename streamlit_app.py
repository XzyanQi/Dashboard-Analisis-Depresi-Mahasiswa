import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Dashboard Analisis Depresi Mahasiswa",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
/* Dark professional theme */
.stApp {
    background-color: #1a1a2e;
}

/* Header */
.header {
    background-color: #16213e;
    padding: 24px 28px;
    border-radius: 8px;
    color: #eaeaea;
    margin-bottom: 24px;
    border-left: 4px solid #4a69bd;
}

.header h2 {
    margin: 0 0 8px 0;
    font-size: 1.5rem;
    font-weight: 600;
    color: #ffffff;
}

.header p {
    margin: 0;
    color: #b8b8b8;
    font-size: 0.9rem;
}

/* Metric Cards */
.card {
    background-color: #16213e;
    padding: 20px;
    border-radius: 8px;
    text-align: center;
    border: 1px solid #2a3f5f;
}

.metric-title {
    font-size: 12px;
    color: #8d9db6;
    font-weight: 500;
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.metric-value {
    font-size: 28px;
    font-weight: 700;
    color: #ffffff;
}

.metric-value.blue { color: #5dade2; }
.metric-value.red { color: #e74c3c; }
.metric-value.green { color: #58d68d; }
.metric-value.purple { color: #af7ac5; }

/* Subheaders */
h3, .stSubheader {
    color: #eaeaea !important;
    font-weight: 600 !important;
    font-size: 1.1rem !important;
}

/* Filter selectbox */
.stSelectbox label {
    color: #b8b8b8 !important;
}

.stSelectbox > div > div {
    background-color: #16213e !important;
    border: 1px solid #2a3f5f !important;
    color: #eaeaea !important;
}

/* Caption text */
.stCaption {
    color: #8d9db6 !important;
}

/* Legend for correlation */
.legend-box {
    display: flex;
    justify-content: center;
    gap: 24px;
    font-size: 12px;
    margin-top: 12px;
    color: #b8b8b8;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
}

.legend-color {
    width: 14px;
    height: 14px;
    border-radius: 3px;
}

/* Hide Streamlit branding */
#MainMenu, footer, header {
    visibility: hidden;
}

/* Responsive */
@media (max-width: 768px) {
    .header h2 { font-size: 1.2rem; }
    .metric-value { font-size: 22px; }
}
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=3600)
def load_data():
    df = pd.read_csv("dataakhir_student_depression_data.csv")
    df.columns = df.columns.str.strip()
    
    rename_map = {
        "Academic Pressure": "Tekanan Akademik",
        "Financial Stress": "Tekanan Finansial",
        "Sleep Duration": "Durasi Tidur",
        "Degree": "Jenjang Pendidikan",
        "CGPA": "IPK",
        "Study Satisfaction": "Kepuasan Studi",
        "Dietary Habits": "Pola Makan",
        "Family History of Mental Illness": "Riwayat Keluarga"
    }
    df.rename(columns=rename_map, inplace=True)
    
    stress_map = {"Low": 1, "Moderate": 3, "High": 4, "Very High": 5}
    
    for col in ["Tekanan Akademik", "Tekanan Finansial"]:
        df[col] = df[col].apply(lambda x: stress_map.get(str(x).strip().title(), x) if pd.notna(x) else x)
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())
    
    df["IPK"] = pd.to_numeric(df["IPK"], errors="coerce")
    df["IPK"] = df["IPK"].apply(lambda x: x / 2.5 if pd.notna(x) and x > 4 else x)
    df["IPK"] = df["IPK"].fillna(df["IPK"].median())
    
    sleep_map = {
        "Less than 5 hours": 4,
        "5-6 hours": 5.5,
        "6-7 hours": 6.5,
        "7-8 hours": 7.5,
        "More than 8 hours": 8.5
    }
    df["Sleep_Num"] = df["Durasi Tidur"].map(sleep_map)
    df["Sleep_Num"] = df["Sleep_Num"].fillna(df["Sleep_Num"].median())
    
    df["Study_Num"] = df["Kepuasan Studi"].apply(lambda x: stress_map.get(str(x).strip().title(), x) if pd.notna(x) else x)
    df["Study_Num"] = pd.to_numeric(df["Study_Num"], errors="coerce")
    df["Study_Num"] = df["Study_Num"].fillna(df["Study_Num"].median())
    
    return df

df = load_data()

st.markdown("""
<div class="header">
    <h2>Dashboard Analisis Depresi Mahasiswa</h2>
    <p>Visualisasi data faktor penyebab depresi mahasiswa berdasarkan gaya hidup, tekanan akademik, dan kondisi psikologis</p>
</div>
""", unsafe_allow_html=True)

f1, f2, f3 = st.columns(3)
with f1:
    gender = st.selectbox("Filter Gender", ["Semua"] + sorted(df["Gender"].dropna().unique().tolist()))
with f2:
    degree = st.selectbox("Filter Degree", ["Semua"] + sorted(df["Jenjang Pendidikan"].dropna().unique().tolist()))
with f3:
    city = st.selectbox("Filter Kota", ["Semua"] + sorted(df["City"].dropna().unique().tolist()))

df_f = df.copy()
if gender != "Semua":
    df_f = df_f[df_f["Gender"] == gender]
if degree != "Semua":
    df_f = df_f[df_f["Jenjang Pendidikan"] == degree]
if city != "Semua":
    df_f = df_f[df_f["City"] == city]

total = len(df_f)
depresi = df_f[df_f["Depression_Label"] == "Yes"]
depresi_pct = len(depresi) / total * 100 if total > 0 else 0

k1, k2, k3, k4 = st.columns(4)

def metric_card(col, title, value, color_class):
    col.markdown(f"""
    <div class="card">
        <div class="metric-title">{title}</div>
        <div class="metric-value {color_class}">{value}</div>
    </div>
    """, unsafe_allow_html=True)

metric_card(k1, "Total Mahasiswa", f"{total:,}", "blue")
metric_card(k2, "Tingkat Depresi", f"{depresi_pct:.1f}%", "red")
metric_card(k3, "Rata-rata Tidur", f"{df_f['Sleep_Num'].mean():.1f} jam", "green")
metric_card(k4, "Rata-rata IPK", f"{df_f['IPK'].mean():.2f}", "purple")

st.markdown("<br>", unsafe_allow_html=True)

chart_layout = dict(
    plot_bgcolor="#1a1a2e",
    paper_bgcolor="#16213e",
    font=dict(color="#eaeaea", size=11),
    margin=dict(t=40, b=40, l=50, r=30),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=-0.25,
        xanchor="center",
        x=0.5,
        font=dict(color="#b8b8b8")
    )
)

chart_config = {'displayModeBar': False, 'responsive': True}

c1, c2 = st.columns(2)

with c1:
    st.subheader("Distribusi Depresi Berdasarkan Gender")
    df_chart1 = df_f[["Gender", "Depression_Label"]].copy()
    df_chart1["Status"] = df_chart1["Depression_Label"].map({"Yes": "Depresi", "No": "Tidak Depresi"})
    
    fig1 = px.histogram(
        df_chart1, 
        x="Gender", 
        color="Status",
        barmode="group",
        color_discrete_map={"Depresi": "#e74c3c", "Tidak Depresi": "#58d68d"}
    )
    fig1.update_layout(**chart_layout, xaxis_title="", yaxis_title="Jumlah")
    fig1.update_xaxes(tickfont=dict(color="#b8b8b8"))
    fig1.update_yaxes(tickfont=dict(color="#b8b8b8"), gridcolor="#2a3f5f")
    st.plotly_chart(fig1, use_container_width=True, config=chart_config)

with c2:
    st.subheader("Proporsi Faktor Penyebab Depresi")
    
    factor_data = {
        "Tidur Rendah": (depresi["Sleep_Num"] < 5.5).sum(),
        "Kepuasan Studi": (depresi["Study_Num"] <= 2).sum(),
        "Stres Finansial": (depresi["Tekanan Finansial"] >= 4).sum(),
        "Tekanan Akademik": (depresi["Tekanan Akademik"] >= 4).sum()
    }
    
    if "Pola Makan" in depresi.columns:
        factor_data["Pola Makan"] = (depresi["Pola Makan"] != "Healthy").sum()
    if "Riwayat Keluarga" in depresi.columns:
        factor_data["Riwayat Keluarga"] = (depresi["Riwayat Keluarga"] == "Yes").sum()
    
    colors = ["#5dade2", "#af7ac5", "#f5b041", "#e74c3c", "#58d68d", "#85c1e9"]
    
    fig2 = px.pie(
        names=list(factor_data.keys()), 
        values=list(factor_data.values()), 
        hole=0.5,
        color_discrete_sequence=colors
    )
    fig2.update_traces(
        textposition='outside', 
        textinfo='percent',
        textfont=dict(color="#eaeaea", size=11),
        marker=dict(line=dict(color='#1a1a2e', width=2))
    )
    fig2.update_layout(
        plot_bgcolor="#1a1a2e",
        paper_bgcolor="#16213e",
        font=dict(color="#eaeaea"),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.3,
            xanchor="center",
            x=0.5,
            font=dict(color="#b8b8b8", size=10)
        ),
        margin=dict(t=20, b=60, l=20, r=20)
    )
    st.plotly_chart(fig2, use_container_width=True, config=chart_config)

c3, c4 = st.columns(2)

with c3:
    st.subheader("Korelasi Antar Variabel Utama")
    
    corr_cols = ["Sleep_Num", "IPK", "Tekanan Akademik", "Tekanan Finansial", "Study_Num"]
    corr = df_f[corr_cols].corr()
    
    label_map = {
        "Sleep_Num": "Tidur", 
        "IPK": "IPK", 
        "Tekanan Akademik": "Akademik", 
        "Tekanan Finansial": "Finansial", 
        "Study_Num": "Studi"
    }
    corr.rename(index=label_map, columns=label_map, inplace=True)
    
    fig3 = px.imshow(
        corr, 
        text_auto=".2f",
        color_continuous_scale=[
            [0.0, "#2980b9"],    
            [0.35, "#5dade2"],   
            [0.5, "#34495e"],    
            [0.65, "#e59866"],    
            [1.0, "#c0392b"]     
        ],
        zmin=-1, 
        zmax=1,
        aspect="equal"
    )
    
    fig3.update_traces(
        textfont=dict(size=12, color="#ffffff"),
        hovertemplate="<b>%{x}</b> - <b>%{y}</b><br>Korelasi: %{z:.2f}<extra></extra>"
    )
    
    fig3.update_layout(
        coloraxis_showscale=False,
        plot_bgcolor="#1a1a2e",
        paper_bgcolor="#16213e",
        font=dict(color="#eaeaea", size=11),
        margin=dict(t=10, b=10, l=10, r=10)
    )
    fig3.update_xaxes(side="bottom", tickfont=dict(color="#b8b8b8", size=11))
    fig3.update_yaxes(tickfont=dict(color="#b8b8b8", size=11))
    
    st.plotly_chart(fig3, use_container_width=True, config=chart_config)
    
    st.markdown("""
    <div class="legend-box">
        <div class="legend-item">
            <span class="legend-color" style="background-color: #2980b9;"></span>
            <span>Negatif</span>
        </div>
        <div class="legend-item">
            <span class="legend-color" style="background-color: #34495e;"></span>
            <span>Netral</span>
        </div>
        <div class="legend-item">
            <span class="legend-color" style="background-color: #c0392b;"></span>
            <span>Positif</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.subheader("Durasi Tidur vs Status Depresi")
    
    sleep_label_map = {
        "Less than 5 hours": "<5 jam",
        "5-6 hours": "5-6 jam",
        "6-7 hours": "6-7 jam",
        "7-8 hours": "7-8 jam",
        "More than 8 hours": ">8 jam"
    }
    
    df_c4 = df_f[["Durasi Tidur", "Depression_Label"]].copy()
    df_c4["Durasi"] = df_c4["Durasi Tidur"].map(sleep_label_map)
    df_c4["Status"] = df_c4["Depression_Label"].map({"Yes": "Depresi", "No": "Tidak Depresi"})
    
    df_grouped = df_c4.groupby(["Durasi", "Status"]).size().reset_index(name="Jumlah")
    category_order = ["<5 jam", "5-6 jam", "6-7 jam", "7-8 jam", ">8 jam"]
    
    fig4 = px.bar(
        df_grouped, 
        x="Durasi", 
        y="Jumlah",
        color="Status",
        barmode="group",
        color_discrete_map={"Depresi": "#e74c3c", "Tidak Depresi": "#58d68d"},
        category_orders={"Durasi": category_order}
    )
    
    fig4.update_layout(**chart_layout, xaxis_title="Durasi Tidur", yaxis_title="Jumlah")
    fig4.update_xaxes(tickfont=dict(color="#b8b8b8"))
    fig4.update_yaxes(tickfont=dict(color="#b8b8b8"), gridcolor="#2a3f5f")
    
    st.plotly_chart(fig4, use_container_width=True, config=chart_config)
    
    st.caption("Durasi tidur yang lebih rendah cenderung berkorelasi dengan tingkat depresi yang lebih tinggi")

st.markdown("""
<div style="text-align: center; padding: 24px; color: #6c757d; font-size: 11px; margin-top: 32px; border-top: 1px solid #2a3f5f;">
    Dashboard Analisis Depresi Mahasiswa | Data untuk tugas akhir visualisasi data
</div>
""", unsafe_allow_html=True)
