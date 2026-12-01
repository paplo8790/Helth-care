# Health Care Analytics Dashboard

A 3-page interactive healthcare analytics app built with Python, Streamlit, Pandas and Plotly.

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start the app:

```bash
streamlit run app.py
```

## Pages
- Cover: project title, supervisor and team members.
- Patient Overview: demographics, admissions, age groups, conditions and trends.
- Medical & Financial: billing, insurance, medication, test results and length of stay.

## Dataset
The app reads `data/healthcare_enhanced_after_v2.csv`. Keep the CSV in that location.

## Notes
- Filters are available in the sidebar on each dashboard page.
- Plotly charts support point selection/highlighting interactions.
- The layout is optimized for a wide desktop screen. Actual fit depends on browser zoom, display resolution and sidebar state.
