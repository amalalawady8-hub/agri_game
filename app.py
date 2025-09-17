import streamlit as st
from datetime import datetime
import pandas as pd
import numpy as np
import plotly.express as px  # type: ignore
from data_fetch import fetch_power_timeseries, load_sample_ndvi, load_sample_smap
from game_engine import FarmGame
import json, os

st.set_page_config(layout="wide", page_title="AgriSat v2 — Educational Farm Game", initial_sidebar_state="expanded")

# Sidebar / header
st.sidebar.image("assets/logo.png", width=120)
st.sidebar.title("AgriSat — لعبة تعليمية زراعية (نسخة مطورة)")
st.sidebar.markdown("تحكمي في مزرعتك باستخدام بيانات ناسا. النسخة هذه تتضمن أوضاع لعب، حفظ/تحميل، وتوصيات ذكية.")

# Persistent save folder
SAVE_DIR = "saves"
os.makedirs(SAVE_DIR, exist_ok=True)

# Tabs
tabs = st.tabs(["Dashboard", "Play", "Tutorial", "Settings"])

with tabs[0]:
    st.header("لوحة المزرعة")
    st.markdown("هذه الصفحة تعرض لمحة عن بيانات الموقع المُحمّلة والنتائج الملخّصة.")
    lat = st.number_input("Latitude (خط العرض)", value=30.0444, format="%.4f", key="dash_lat")
    lon = st.number_input("Longitude (خط الطول)", value=31.2357, format="%.4f", key="dash_lon")
    if st.button("Load sample data (quick)"):
        start = datetime(2020,1,1); end = datetime(2020,12,31)
        power_df, src = fetch_power_timeseries(lat, lon, start, end)
        ndvi_df = load_sample_ndvi()
        smap_df = load_sample_smap()
        st.success(f"Loaded data (source: {src})")
        st.session_state['power_df'] = power_df.to_dict(orient='list')
        st.session_state['ndvi_df'] = ndvi_df.to_dict(orient='list')
        st.session_state['smap_df'] = smap_df.to_dict(orient='list')
        st.rerun()

    if 'power_df' in st.session_state:
        power_df = pd.DataFrame(st.session_state['power_df'])
        st.subheader("مُلخّص POWER")
        cols = st.columns(3)
        cols[0].metric("Avg T (°C)", f"{np.mean(power_df['T2M']):.2f}")
        cols[1].metric("Total Rain (mm)", f"{np.sum(power_df['PRECTOT']):.1f}")
        ndvi = pd.DataFrame(st.session_state['ndvi_df'])
        cols[2].metric("Avg NDVI", f"{ndvi['ndvi'].mean():.3f}")
        st.plotly_chart(px.line(power_df, x='date', y=['T2M','PRECTOT'], title='Temp & Precip'), use_container_width=True)

with tabs[1]:
    st.header("اللعب — إدارة الموسم")
    if 'power_df' not in st.session_state:
        st.warning("لا توجد بيانات محملة. استخدمي لوحة Dashboard لتحميل بيانات العيّنة أولاً.")
    else:
        power_df = pd.DataFrame(st.session_state['power_df'])
        ndvi_df = pd.DataFrame(st.session_state['ndvi_df'])
        smap_df = pd.DataFrame(st.session_state['smap_df'])

        preset = st.selectbox("اختر سيناريو جاهز", ["Normal Season","Dry Season (low rain)","Wet Season (high rain)","Heatwave Season"])
        if preset == "Dry Season (low rain)":
            power_df['PRECTOT'] = power_df['PRECTOT'] * 0.3
        elif preset == "Wet Season (high rain)":
            power_df['PRECTOT'] = power_df['PRECTOT'] * 1.8
        elif preset == "Heatwave Season":
            power_df['T2M'] = power_df['T2M'] + 4.0

        if 'farm_obj' not in st.session_state:
            st.session_state['farm_obj'] = FarmGame(0,0,power_df,ndvi_df,smap_df,starting_budget=1000)
            st.session_state['history'] = []
        farm = st.session_state['farm_obj']

        st.subheader("استراتيجية الموسم")
        irrigation = st.slider("معدل الري اليومي (0..10)", 0, 10, 4)
        fertilization = st.selectbox("تسميد", ["None","Organic (low)","Conventional (high)"])
        grazing = st.selectbox("إدارة ماشية", ["No grazing","Light grazing","Intensive grazing"])

        recom = farm.recommend(irrigation, fertilization)
        st.info(f"توصية ذكية: {recom}")

        if st.button("Simulate season and advance"):
            res = farm.simulate_season(irrigation, fertilization, grazing)
            st.session_state['history'].append(res)
            st.success("تمت المحاكاة — نتيجة الموسم محفوظة في السجل.")
            st.write(res['details'])
            st.metric("Yield %", f"{res['yield_pct']*100:.1f}%")
            history_df = pd.DataFrame([{
                'season': i+1,
                'yield_pct': h['yield_pct'],
                'budget': h['budget']
            } for i,h in enumerate(st.session_state['history'])])
            st.plotly_chart(px.bar(history_df, x='season', y='yield_pct', title='Historic yield %'), use_container_width=True)

        st.markdown("### حفظ/تحميل اللعبة")
        slot_name = st.text_input("اسم الحفظ", value="my_save_1")
        if st.button("Save game"):
            payload = {
                'power_df': power_df.to_dict(orient='records'),
                'ndvi_df': ndvi_df.to_dict(orient='records'),
                'smap_df': smap_df.to_dict(orient='records'),
                'history': st.session_state.get('history', [])
            }
            fname = os.path.join(SAVE_DIR, f"{slot_name}.json")
            with open(fname, 'w', encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            st.success(f"Saved to {fname}")
        if st.button("Load game"):
            fname = os.path.join(SAVE_DIR, f"{slot_name}.json")
            if os.path.exists(fname):
                with open(fname, encoding="utf-8") as f:
                    payload = json.load(f)
                st.session_state['power_df'] = pd.DataFrame(payload['power_df']).to_dict(orient='list')
                st.session_state['ndvi_df'] = pd.DataFrame(payload['ndvi_df']).to_dict(orient='list')
                st.session_state['smap_df'] = pd.DataFrame(payload['smap_df']).to_dict(orient='list')
                st.session_state['history'] = payload.get('history', [])
                st.success(f"Loaded {fname}")
                st.rerun()
            else:
                st.error("لم يتم العثور على ملف الحفظ.")

with tabs[2]:
    st.header("Tutorial & Learning")
    st.markdown("""**ماذا تتعلم؟**

- قراءة NDVI وفهم ما يعنيه لصحة المحصول.
- استخدام رطوبة التربة لتقدير حاجات الري.
- تقييم خيارات التسميد مقابل التكلفة.

**مهمات**:
1. حاول تقليل تكلفة الري بنسبة 20% دون خفض الإنتاج أكثر من 10%.
2. جرّب سيناريو الجفاف وراقب كيف تتغير التوصيات.
""")
    st.markdown("### Quizzes")
    q = st.radio("NDVI يدل على:", ["أ) صحة التربة", "ب) صحة الغطاء النباتي", "ج) سرعة الري"])
    if st.button("Check answer"):
        if q.startswith("ب"):
            st.success("صح! NDVI يقيس صحة/خضرة النبات.")
        else:
            st.error("خاطئ — NDVI مرتبط بالخضرة والنشاط النباتي.")

with tabs[3]:
    st.header("Settings & Advanced")
    st.markdown("- يمكنك تمكين استدعاءات البيانات الحقيقية (MODIS/SMAP) باتباع README.")
    st.markdown("- لإنشاء صور حقل عالية الدقة تحتاج إعداد Earthdata / GEE وتهيئة مفاتيح.")
    if st.button("Export project ZIP (downloadable)"):
        st.write("The downloadable zip is available in the project root (provided by the assistant).")
