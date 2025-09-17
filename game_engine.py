import pandas as pd
import numpy as np
from io import StringIO
import json
import math

class FarmGame:
    def __init__(self, lat, lon, power_df, ndvi_df, smap_df, starting_budget=1000):
        self.lat = lat; self.lon = lon
        self.power = self._ensure_df(power_df)
        self.ndvi = self._ensure_df(ndvi_df)
        self.smap = self._ensure_df(smap_df)
        self.starting_budget = starting_budget
        self.seasons_played = 0
        self.achievements = []

    def _ensure_df(self, df):
        if isinstance(df, dict):
            return pd.DataFrame(df)
        return df.copy()

    def recommend(self, current_irrigation, fertilization):
        rain = self.power['PRECTOT'].sum()
        sm = self.smap['soil_moisture'].mean()
        rec = []
        if sm < 0.25 or rain < 200:
            rec.append("Increase irrigation (water low)")
        else:
            rec.append("Irrigation adequate")

        if fertilization == "None" and self.ndvi['ndvi'].mean() < 0.35:
            rec.append("Consider light fertilization to boost NDVI")
        return " | ".join(rec)

    def simulate_season(self, irrigation_level, fertilization, grazing):
        ndvi_mean = float(self.ndvi['ndvi'].mean())
        total_rain = float(self.power['PRECTOT'].sum())
        sm_mean = float(self.smap['soil_moisture'].mean())

        yield_factor = np.clip((ndvi_mean - 0.1) / 0.6, 0.3, 1.4)
        rain_factor = 1.0
        if total_rain < 150:
            rain_factor = 0.75
        elif total_rain > 700:
            rain_factor = 1.1

        sm_effective = np.clip(sm_mean + 0.02*irrigation_level, 0, 1)

        if fertilization == "None":
            fert_factor = 1.0; fert_cost = 0
        elif fertilization == "Organic (low)":
            fert_factor = 1.08; fert_cost = 60
        else:
            fert_factor = 1.18; fert_cost = 140

        if grazing == "No grazing":
            graze_factor = 1.0; graze_income = 0
        elif grazing == "Light grazing":
            graze_factor = 0.98; graze_income = 90
        else:
            graze_factor = 0.9; graze_income = 220

        base_yield = yield_factor * rain_factor * (0.6 + 0.4*fert_factor) * (0.6 + 0.4*sm_effective) * graze_factor
        base_yield = float(np.clip(base_yield, 0, 2.0))

        irrigation_cost = irrigation_level * 6.0 * (1 + 0.08*irrigation_level)
        budget = self.starting_budget - irrigation_cost - fert_cost + graze_income

        ach = []
        if base_yield > 1.2:
            ach.append("High Yield Master")
        if irrigation_cost < 100 and base_yield > 0.8:
            ach.append("Water Efficient")

        self.seasons_played += 1
        res = {
            'season': self.seasons_played,
            'yield_pct': base_yield,
            'budget': budget,
            'details': {
                'ndvi_mean': ndvi_mean,
                'total_rain_mm': total_rain,
                'soil_moisture_mean': sm_mean,
                'irrigation_cost': irrigation_cost,
                'fert_cost': fert_cost,
                'graze_income': graze_income,
                'fert_strategy': fertilization,
                'grazing': grazing,
                'irrigation_level': irrigation_level
            }
        }
        res['details']['achievements'] = ach
        self.achievements.extend(ach)
        return res

    def season_summary_to_csv(self, result):
        out = StringIO()
        rows = []
        rows.append(['season', result['season']])
        rows.append(['yield_pct', result['yield_pct']])
        rows.append(['budget', result['budget']])
        for k,v in result['details'].items():
            rows.append([k, v])
        for r in rows:
            out.write(f"{r[0]},{r[1]}\n")
        return out.getvalue()
