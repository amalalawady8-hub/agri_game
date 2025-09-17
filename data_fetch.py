import requests
import pandas as pd
from datetime import datetime
import os

SAMPLE_DIR = os.path.join(os.path.dirname(__file__), "sample_data")

def fetch_power_timeseries(lat, lon, start_date, end_date):
    if hasattr(start_date, 'strftime'):
        start = start_date.strftime("%Y%m%d")
        end = end_date.strftime("%Y%m%d")
    else:
        start = str(start_date); end = str(end_date)

    url = f"https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,PRECTOT&start={start}&end={end}&latitude={lat}&longitude={lon}&format=JSON"
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        params = data['properties']['parameter']
        df = pd.DataFrame(params).T
        df.index = pd.to_datetime(df.index, format="%Y%m%d")
        df = df.reset_index().rename(columns={'index':'date'})
        return df[['date','T2M','PRECTOT']], 'API'
    except Exception as e:
        sample = os.path.join(SAMPLE_DIR, "power_sample.csv")
        df = pd.read_csv(sample, parse_dates=['date'])
        return df, 'sample (fallback)'

def load_sample_ndvi():
    sample = os.path.join(SAMPLE_DIR, "ndvi_sample.csv")
    df = pd.read_csv(sample, parse_dates=['date'])
    return df

def load_sample_smap():
    sample = os.path.join(SAMPLE_DIR, "smap_sample.csv")
    df = pd.read_csv(sample, parse_dates=['date'])
    return df

def fetch_modis_ndvi_placeholder(*args, **kwargs):
    raise NotImplementedError("MODIS fetching not implemented in offline demo. See README for steps to enable.")
