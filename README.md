# AgriSat v2 - Educational Agricultural Game (Polished Prototype)

This is an enhanced prototype of the AgriSat educational game, showcasing how NASA datasets
can be used to teach sustainable agricultural decision-making.

## New & Improved features
- Tabs: Dashboard, Play, Tutorial, Settings
- Scenario presets (Dry/Wet/Heatwave)
- Recommendation engine (simple rules)
- Achievements and history tracking across seasons
- Save / Load game state locally (JSON)
- Better UI and explanations for players

## Running locally
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Run the Streamlit app:
   ```
   streamlit run app.py
   ```

## Enabling real high-res datasets (MODIS/SMAP)
- This prototype includes placeholders for MODIS/SMAP fetching. To enable real datasets:
  1. Register for NASA Earthdata (https://earthdata.nasa.gov/) and configure credentials.
  2. Option A (recommended for advanced use): Use Google Earth Engine (GEE) Python API to fetch MODIS/Sentinel NDVI, and export to your project folder.
     - See: https://developers.google.com/earth-engine/python_install
  3. Option B: Use NASA LP DAAC or LP-DAAC Data Pool to download scenes (requires parsing and compositing).
- After obtaining NDVI/SMAP files, place them in `sample_data/` and adapt `data_fetch.py` to load them.

## Notes
- The app by default uses sample data so you can run offline.
- For deployment to a public host, be mindful of API keys and data usage limits.

## Next steps / Ideas
- Multiplayer/leaderboard (requires backend DB)
- AR overlay of NDVI on field images (mobile)
- More advanced crop models and economic simulation
