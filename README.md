# Fake Earthquakes 🌍💥

**CS513 final project (Option 1: team classification)** by Saxi, Ami and Disha

Can we tell a natural earthquake from a man-made blast (quarry blast, explosion,
mining explosion) using only what a seismic network records?

## Related work and what is different here
- **Wiemer & Baer (2000)** remove quarry blasts from catalogs by mapping regions where too many events happen
  in daytime. That filters whole areas, not single events, and needs no labels.
- **Kortström et al. (2016)** (SVM on signal energy) and **Linville et al. (2019)** (deep networks on spectrograms,
  above 98% agreement with analysts) classify single events from their recorded waveforms.
- **This project** classifies each event from the downloadable catalog record only (time, location, depth,
  magnitude, station statistics) plus a public mine registry, with no waveforms. It also checks which catalog
  fields leak the analyst's decision (the hand-set depth) and tests on a future year and on unseen regions.

## Data
- **Source 1, events:** [USGS Earthquake Catalog API](https://earthquake.usgs.gov/fdsnws/event/1/),
  analyst-reviewed events, 2022–2024, US and nearby region (359,391 events)
- **Source 2, context:** [MSHA Mines data set](https://arlweb.msha.gov/OpenGovernmentData/OGIMSHA.asp)
  (U.S. Dept. of Labor), 47,123 US mines with location and type. Joined to each event as the distance
  to the nearest operating surface / underground mine and the number of surface mines within 10 km.
- **Label:** the USGS `type` field
  - `label_binary`: natural (0) vs. man-made (1), the main task
  - `label_multi`: earthquake / quarry blast / explosion / mining explosion
- Heavily imbalanced: about 98% earthquakes, so judge models by F1 / PR-AUC, not accuracy.

## Setup
Python 3.11 or newer (tested with 3.13).

Mac / Linux:
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
brew install libomp          # Mac only, needed by XGBoost
```

Windows (PowerShell):
```powershell
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Run
```bash
.venv/bin/python src/download.py         # USGS events -> data/raw/*.csv (a few minutes)
.venv/bin/python src/download_mines.py   # MSHA mines -> data/external/mines.csv
.venv/bin/python src/prep.py             # builds data/processed/events.csv
.venv/bin/jupyter notebook notebooks/    # open 01, 02, then 03
```
On Windows use `.venv\Scripts\python` and `.venv\Scripts\jupyter` instead of `.venv/bin/...`.

The full data is not in the repo (the processed table is about 110 MB); the scripts download it. To see the data without
downloading anything:
- `data/sample/usgs_sample_2024.csv`: 20 real reviewed events from March 2024, 5 per class, in the raw USGS format.
- `data/sample/events_sample.csv`: 2,000 rows of the processed, model-ready table (1,400 earthquakes + 200 of each blast
  type, so not the real class balance), made by `python src/make_sample.py`.

## Layout
| Path | What |
|---|---|
| `data/sample/usgs_sample_2024.csv` | 20 real raw USGS rows (5 per class), shown in notebook 01 |
| `data/sample/events_sample.csv` | 2,000-row stratified sample of the processed table |
| `src/download.py` | USGS API download, monthly chunks (20k-row API limit) |
| `src/download_mines.py` | MSHA mines download (second data source) |
| `src/prep.py` | Cleaning, local-time features, mine-distance features, labels, feature lists |
| `src/make_sample.py` | Writes `data/sample/events_sample.csv` from the processed table |
| `src/plot_style.py` | Shared chart style: large text for projectors, deck colours |
| `src/evaluate.py` | Shared split, preprocessing and metrics, so every model is compared the same way |
| `notebooks/01_eda_and_baseline.ipynb` | EDA, leakage check, sanity baseline |
| `notebooks/02_models.ipynb` | All models, comparison, leakage experiment, 4-class, SHAP, error map, takeaways |
| `notebooks/03_robustness_and_mines.ipynb` | Hand-set depth check, mine features, spatial hold-out test, honest-model SHAP |
| `figures/` | Saved charts for the slides |
| [`slides/…Final Presentation.pdf`](slides/Fake%20Earthquakes%20%E2%80%93%20CS513%20Final%20Presentation.pdf) | Final presentation slides (PDF, 17 slides) |
| [`slides/…Final Presentation.pptx`](slides/Fake%20Earthquakes%20%E2%80%93%20CS513%20Final%20Presentation.pptx) | Same slides as PowerPoint, with speaker notes |
| `slides/deck-source/` | HTML source of each slide, with speaker notes |

## Results
**Which number answers which question:**

| Use case | Model | F1 (blast) |
|---|---|---|
| Clean an already-reviewed catalog | XGBoost, catalog features incl. depth | **0.966** |
| Screen new events before review (no depth) | XGBoost, no depth + mine distances | **0.917** |
| Same, in regions never seen in training | spatial hold-out (2°×2° blocks, GroupKFold) | **0.720** |

### Algorithm comparison (2024 test set, catalog features incl. depth)
| Model | F1 (blast) | PR-AUC |
|---|---|---|
| XGBoost (tuned + threshold) | **0.966** | 0.987 |
| Random Forest | 0.957 | 0.980 |
| Decision Tree (tuned) | 0.913 | 0.845 |
| kNN | 0.585 | 0.634 |
| Logistic Regression | 0.552 | 0.842 |
| Naive Bayes | 0.143 | 0.420 |

Full table: `figures/model_comparison.csv`. Takeaways are at the end of `02_models.ipynb` and `03_robustness_and_mines.ipynb`.

### What the mine data adds (XGBoost, no depth)
| Test | USGS only | + MSHA mines |
|---|---|---|
| 2024 test year | 0.881 | **0.917** |
| Unseen regions | 0.640 | **0.720** |
| 2024, no coordinates | 0.539 | **0.865** |
| Unseen regions, no coordinates | 0.428 | **0.650** |

## Data-quality notes
- **Leakage:** `net`, `locationSource`, `magSource`, fixed round depths
  (`depth_is_round`) and `depthError` (a 31.61 km placeholder on 63–74% of blasts) reveal the label through how networks record blasts.
  They are kept in `LEAKY`, excluded from the main models, and used only in the
  with/without leakage experiment.
- **Depth is mostly an analyst label for blasts:** 98% of blasts (vs. 9% of earthquakes) have a hand-set
  depth (`depth_fixed`). Depth-based scores therefore apply only to already-reviewed catalogs; the
  before-review model drops depth. On the 32 blasts in 2024 with a computed depth, the depth model catches 13
  and the no-depth + mines model catches 25.
- **Unreviewed events** (`status = automatic`) are dropped because their labels aren't verified.
- **Missing values:** `nst`, `gap`, `magError`, `dmin` and `horizontalError` are 32–42% empty.
  They're median-imputed, with `*_missing` flag columns.
- **Time:** UTC is converted to local *solar* time from longitude, giving a day/night signal.

## Presentation
- **Slides:** [PDF](slides/Fake%20Earthquakes%20%E2%80%93%20CS513%20Final%20Presentation.pdf) · [PowerPoint](slides/Fake%20Earthquakes%20%E2%80%93%20CS513%20Final%20Presentation.pptx). 17 slides, about 11.5 minutes plus Q&A.

## References
1. U.S. Geological Survey. *Earthquake Catalog (ComCat), FDSN Event Web Service.* https://earthquake.usgs.gov/fdsnws/event/1/. Accessed November 2026.
2. U.S. Department of Labor, Mine Safety and Health Administration. *Mines data set*, Open Government Data. https://arlweb.msha.gov/OpenGovernmentData/OGIMSHA.asp. Accessed November 2026.
3. Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *JMLR*, 12, 2825–2830.
4. Chen, T. & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *Proc. 22nd ACM SIGKDD*, 785–794.
5. Chawla, N. V., Bowyer, K. W., Hall, L. O. & Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority Over-sampling Technique. *JAIR*, 16, 321–357.
6. Lundberg, S. M. & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. *NeurIPS 30*.
7. Breiman, L. (2001). Random Forests. *Machine Learning*, 45(1), 5–32.
8. Lemaître, G., Nogueira, F. & Aridas, C. K. (2017). Imbalanced-learn: A Python Toolbox to Tackle the Curse of Imbalanced Datasets in Machine Learning. *JMLR*, 18(17), 1–5.
9. Wiemer, S. & Baer, M. (2000). Mapping and removing quarry blast events from seismicity catalogs. *Bulletin of the Seismological Society of America*, 90(2), 525–530.
10. Kortström, J., Uski, M. & Tiira, T. (2016). Automatic classification of seismic events within a regional seismograph network. *Computers & Geosciences*. https://doi.org/10.1016/j.cageo.2015.11.006
11. Linville, L., Pankow, K. & Draelos, T. (2019). Deep learning models augment analyst decisions for event discrimination. *Geophysical Research Letters*, 46(7). https://doi.org/10.1029/2018GL081119

## Task split
| | Saxi | Ami | Disha |
|---|---|---|---|
| Data | Download, cleaning, time features | EDA charts | Leakage analysis |
| Models | 5-fold cross-validation, shared evaluation code (src/evaluate.py) | DT, kNN, NB, LR | RF, XGBoost, SMOTE, tuning |
| Results | Evaluation and comparison table | Confusion matrices | SHAP, misclassification map |
| Slides | Intro, data, prep | Baselines, EDA | Advanced, conclusion |
