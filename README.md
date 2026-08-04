# ⚡ GridSense AI — Intelligent Power Plant Monitoring

An AI-powered anomaly detection and geospatial monitoring system for Nigeria's electricity sector. GridSense AI ingests NERC plant-level operational data, engineers performance indicators, flags anomalous plants using an unsupervised machine learning pipeline, and visualises plant health on an interactive national dashboard.

## Overview

Nigeria's installed generation capacity exceeds 13 GW, yet actual output consistently falls short due to outages, maintenance issues, gas supply constraints, and operational inefficiencies. Monitoring dozens of plants for abnormal behaviour is currently a manual process. GridSense AI automates this by:

1. Cleaning and engineering features from raw NERC plant data
2. Training an **Isolation Forest** anomaly detection model, cross-checked against a **Local Outlier Factor (LOF)** model
3. Scoring every plant-month record with an anomaly score, a health status (Healthy / Warning / Critical), and a top driver explaining *why* it was flagged
4. Surfacing the results in an interactive **Streamlit** dashboard with a national plant health map

## Repository structure

```
GridSenseAI/
├── app.py                                  # Streamlit dashboard
├── GridSense_Pipeline_Notebook_Clean.ipynb # Data cleaning, feature engineering, modelling
├── requirements.txt
├── data/
│   ├── nerc_dataset_plant_level_GridAI.csv     # Raw NERC input data
│   ├── gridsense_ai_cleaned_dataset.csv        # Cleaned + feature-engineered dataset
│   └── gridsense_model_output_streamlit.csv    # Scored output consumed by the dashboard
└── docs/
    └── Why_Isolation_Forest.docx            # Model selection rationale & references
```

## Data dictionary (key columns)

| Column | Description |
|---|---|
| `plant` | Plant name/identifier |
| `installed_capacity_mw` | Rated installed capacity (MW) |
| `avg_available_capacity_mw` | Average available capacity (MW) |
| `plant_availability_factor_pct` | % of time plant was available to generate |
| `avg_hourly_generation_mwh_h` | Average hourly generation (MWh/h) |
| `load_factor_pct` | Actual output as a % of available capacity |
| `capacity_utilisation` | Engineered: generation ÷ installed capacity |
| `availability_gap_mw` | Engineered: installed − available capacity |
| `generation_efficiency` | Engineered: generation ÷ available capacity |
| `anomaly_score` | Isolation Forest decision score, min-max scaled 0–1 (higher = more anomalous) |
| `health_status` | `Healthy` (≤0.30) / `Warning` (0.31–0.60) / `Critical` (>0.60) |
| `top_driver` | Feature with the largest peer-group deviation for that plant |
| `lof_agrees` | Whether the LOF cross-check model also flagged this record |

## Model approach

The primary model is an **Isolation Forest**, chosen because it requires no labelled anomalies, scales well, and has a track record in energy/grid monitoring settings. A **Local Outlier Factor** model runs in parallel as an independent cross-check — records flagged by both models carry stronger evidence of a genuine anomaly. Full rationale and references are in [`docs/Why_Isolation_Forest.docx`](docs/Why_Isolation_Forest.docx).

## Setup

**1. Clone the repo**
```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

## Usage

**Run the pipeline notebook** (cleaning → feature engineering → model training → scored CSV):
```bash
jupyter notebook GridSense_Pipeline_Notebook_Clean.ipynb
```

**Launch the dashboard**:
```bash
streamlit run app.py
```
The dashboard reads `data/gridsense_model_output_streamlit.csv`. Re-run the notebook first if you want the dashboard to reflect updated data.

## Contributors

- [Bamidele Sulaiman Ogunsanya]
- Add collaborators via GitHub: **Settings → Collaborators**

## License

This project is licensed under the [MIT License](LICENSE) — free to use, modify, and distribute with attribution.
