# ⚡ GridSense AI

**AI-powered geospatial decision-support system for detecting anomalous power plant performance in Nigeria's electricity sector.**

Developed for the AI Now Data Science and Machine Learning Bootcamp.

---

## What it does

GridSense AI ingests monthly power plant performance data published by Nigeria's Electricity Regulatory Commission (NERC), engineers operational features, and flags plants whose behavior deviates from their peers, without ever seeing a labeled "this plant failed" example. It surfaces **which** plants need attention, **how severe** the deviation is, and **why**, then presents it on a live geospatial dashboard.

## Why it matters

NERC publishes plant-level performance data, but with 28 plants reporting monthly, spotting which ones are quietly underperforming, and why, is not something a person can do by eye. GridSense turns that into an automated, explainable triage tool: a starting point for where to look, not a replacement for field investigation.

## How it works

```
Import & clean → Engineer features → Train models → Validate
                                                          ↓
                          Deploy ← Export output ← Score & label
```

1. **Import & clean**: load the NERC dataset, standardize plant names, handle missing values and duplicates.
2. **Engineer features**: derive capacity utilisation, availability gap, reserve capacity, and peer-relative deviation metrics.
3. **Correlation analysis**: identify and drop redundant features (|r| > 0.9) that would otherwise dilute the model's explainability. See the decision log inside the notebook for the full before/after comparison.
4. **Train models**: Isolation Forest (primary) and Local Outlier Factor (cross-check), run independently so a flag isn't just one algorithm's opinion.
5. **Validate**: check score stability across different contamination assumptions, and measure how often the two models agree.
6. **Score & label**: convert raw model scores into a normalized 0 to 1 anomaly score, a Healthy/Warning/Critical status, and a plain-language `top_driver` explaining *why* a plant was flagged.
7. **Export output**: save the scored results to `gridsense_model_output_streamlit.csv`.
8. **Deploy**: a Streamlit dashboard reads that CSV and presents it on an interactive map of Nigeria.

## Repository structure

```
.
├── GridSense_Pipeline_Notebook_Clean.ipynb   # full analysis, feature engineering, and model pipeline
├── app.py                                     # Streamlit dashboard (self-contained, reads the CSV output)
├── nerc_dataset_plant_level_GridAI.csv        # raw input data (NERC plant-level reporting)
├── gridsense_model_output_streamlit.csv       # generated model output (produced by the notebook)
├── requirements.txt
├── LICENSE
└── README.md
```

`app.py` is maintained as its own file rather than generated inline from the notebook. This keeps the notebook focused on analysis and avoids embedding large binary assets in a file meant for git version history.

## Getting started

```bash
# 1. Clone and enter the repo
git clone <repo-url>
cd gridsense-ai

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the notebook top to bottom to (re)generate the model output
jupyter notebook GridSense_Pipeline_Notebook_Clean.ipynb

# 4. Launch the dashboard
streamlit run app.py
```

The dashboard reads `gridsense_model_output_streamlit.csv`, so the notebook must be run at least once (or the CSV already present in the repo) before starting `app.py`.

## Methodology notes

- **Two independent anomaly-detection models** (Isolation Forest + Local Outlier Factor) are used and cross-checked against each other, rather than relying on a single algorithm's output.
- **No labeled ground truth exists** for "this plant is anomalous." This is inherently an unsupervised problem, and model quality is validated through score stability across different contamination assumptions and inter-model agreement rate, not accuracy or precision metrics.
- **Feature correlation was explicitly checked and addressed.** Four features with |r| > 0.9 against retained features were dropped prior to modeling. See the decision log markdown cell in the notebook for the specific correlation values and the before/after validation of `top_driver` distribution.
- **Explainability (`top_driver`)** is computed independently of the anomaly models themselves, using peer-group-relative (robust z-score) deviation. This answers *why* a plant was flagged, not just *that* it was.

## Known limitations

- The correlation-drop validation and model comparisons were run once on the full available dataset (~250 rows / 9 months), with no held-out test set. This is standard practice for unsupervised anomaly detection at this data scale, but worth noting when evaluating rigor.
- The NERC dataset used is missing a small number of reporting months. This is documented, not backfilled or fabricated.
- This is a prototype, not a certified operational monitoring system. It's designed as a decision-support starting point for human investigation, not an autonomous verdict.

## Future work

- **Held-out validation with a larger dataset.** At the current data scale (~250 rows), holding out a synthetic-anomaly test set would starve the model of training data. With more historical data (for example ~2000 rows), a real precision/recall check becomes feasible: hold out a set of known-normal rows, deliberately inject a handful of synthetic anomalies (extreme, known-corrupted values), and check whether the model actually flags them. This produces genuine ground truth built by the team, rather than relying on NERC to have labeled anomalies.
- **Real-time / IoT integration.** The current pipeline runs on monthly NERC reports. The same modeling approach would extend to continuous data (smart meters, SCADA feeds) without architectural changes; only the refresh cadence would change.
- Expanded feature set as more granular plant-level telemetry becomes available.

## Team

Developed by:

- Segun Fawole (https://github.com/SegT121)
- Oluwatosin Kujembola(https://github.com/VictTosin)
- Israel Taiwo (https://github.com/IsraelTAIWO)
- Irene Ayakazi (https://github.com/irene2024hub)
- Bamidele Ogunsanya (https://github.com/BamBamOguns)
- Kelechi Chima (https://github.com/greatgratitude)
- Daniel Iorbee  (https://github.com/Hembatech)

## License

This project is licensed under the MIT License. You are free to use, modify, distribute, and build upon this software, provided that the original copyright and license notice are included in all copies or substantial portions of the Software.

See the [LICENSE]file for details.
