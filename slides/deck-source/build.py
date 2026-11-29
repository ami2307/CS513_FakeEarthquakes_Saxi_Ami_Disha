import json, sys, datetime, os
D = sys.argv[1]
B = {'hour':'19d6b4a56d689c34b53268e95114be88','depth':'dc2ae04d4e863ee428e6a48145753022','cmp':'6d34ec5149885b3b40dc0c90b914bc05',
     'fixed':'2b9f6f0b83cfe750fa3a9e576643a3d6','mines':'277b772375dc34b072fe4cb3e136493f','shapH':'19928536bb73d7ea2fca4dd0e7213856',
     'cbin':'a118d0ed1b16fad4acffc9fa03fb1133','cmulti':'c2957405af5e6916bf8d80564180bfe2','err':'4872fbd6f6ad1edffb393e14206c08fc',
     'minedist':'2d62628904e515857308f4edc606f752','shap':'07ed22a6ba1312c9275b9a81a7258197','pr':'cd2e7448196e96e0db76042b543aa6e8'}
def img(k, alt, w, h): return f'<img src="/_blob/{B[k]}" alt="{alt}" style="width:{w}px;height:{h}px">'
def foot(): return '<div class="footer"><p>Fake Earthquakes · CS513 Final Project</p><p class="num"></p></div>'
def head(kicker, title): return f'<div class="head"><p class="kicker">{kicker}</p><h2>{title}</h2></div>'
S = {}

S['cover'] = ('dark cover', f'''
<p class="kicker arrive">CS513 · Final project · Team classification</p>
<h1 class="arrive" style="--i:1">Fake Earthquakes</h1>
<p class="lead arrive" style="--i:2;width:1300px">Can a model tell a natural earthquake from a man-made blast, using only what a seismic network records?</p>
<div class="arrive" style="--i:3;display:flex;gap:64px;margin-top:48px">
<p class="muted">Saxi · Ami · Disha</p>
<p class="muted">Data: USGS Earthquake Catalog, 2022–2024</p>
</div>''',
'Speaker: Saxi (about 30 seconds). Introduce the team. Hook: "Every year, thousands of events in the official US earthquake catalog are not earthquakes at all. They are quarry blasts, mining explosions and construction blasts. Our project asks whether a machine learning model can tell them apart."')

S['hook'] = ('', head('The problem', 'Not every earthquake is an earthquake') + '''
<div class="stats" style="margin-top:24px">
<div class="stat arrive"><p class="big hl">8,021</p><p>man-made blasts in the US seismic catalog, 2022–2024</p></div>
<div class="stat arrive" style="--i:1"><p class="big">1 in 45</p><p>catalogued events is a blast, not a quake</p></div>
<div class="stat arrive" style="--i:2"><p class="big">99%</p><p>of quarry blasts happen between 8am and 6pm</p></div>
</div>
<p class="muted" style="width:1400px">Quarries, mines and construction sites shake the ground, and the same seismic networks record them. Today, analysts label them by hand.</p>''' + foot(),
'Speaker: Saxi. Walk through the three numbers. 8,021 = 4,093 quarry blasts + 3,303 explosions + 625 mining explosions in our reviewed 2022–2024 data. 1 in 45 = 2.23% of all events. The 99% daytime figure previews our key finding: blasts follow human working hours.')

S['problem'] = ('dark', head('Problem statement', 'Given only what the network records, is an event natural or man-made?') + '''
<div class="cards">
<div class="card arrive"><p class="n">01</p><h3>Cleaner catalogs</h3><p>Blasts mixed into the earthquake record can distort seismic hazard studies.</p></div>
<div class="card arrive" style="--i:1"><p class="n">02</p><h3>Analyst time</h3><p>Thousands of events a year are reviewed and labelled by hand.</p></div>
<div class="card arrive" style="--i:2"><p class="n">03</p><h3>Explosion monitoring</h3><p>Telling explosions from quakes is the same question behind nuclear test detection.</p></div>
</div>
<p class="muted">Binary task: natural (0) vs. man-made (1). Extension: 4 classes.</p>''' + foot(),
'Speaker: Saxi. State the problem precisely: input = the catalog record (time, location, depth, magnitude, station and error statistics); output = natural or man-made. Explain the three reasons it matters. Mention we also built a 4-class version: earthquake, quarry blast, explosion, mining explosion.')

S['data'] = ('', head('Data', '359,391 analyst-reviewed events from the USGS catalog') + '''
<div class="row">
<div class="col grow">
<ul>
<li><b>Source:</b> USGS Earthquake Catalog API (FDSN event service)</li>
<li><b>Scope:</b> 2022–2024, United States and nearby region</li>
<li><b>Only reviewed events:</b> automatic ones have unverified labels</li>
<li><b>22 raw columns:</b> time, location, depth, magnitude, station counts, error estimates, network</li>
<li><b>Collected with our own script</b> in monthly chunks (the API returns at most 20,000 rows per call)</li>
</ul>
</div>
<div class="col" style="width:700px">
<table>
<tr><th style="width:52%">Class</th><th style="text-align:right">Events</th><th style="text-align:right">Share</th></tr>
<tr><td>Earthquake</td><td style="text-align:right">351,370</td><td style="text-align:right">97.8%</td></tr>
<tr class="hl"><td>Quarry blast</td><td style="text-align:right">4,093</td><td style="text-align:right">1.1%</td></tr>
<tr class="hl"><td>Explosion</td><td style="text-align:right">3,303</td><td style="text-align:right">0.9%</td></tr>
<tr class="hl"><td>Mining explosion</td><td style="text-align:right">625</td><td style="text-align:right">0.2%</td></tr>
</table>
<p class="small muted">Heavily imbalanced: a model that always says "earthquake" is 97.8% accurate and useless.</p>
</div>
</div>''' + foot(),
'Speaker: Saxi. Emphasize this is real government data pulled directly from the USGS API, not a pre-packaged Kaggle or UCI dataset. Explain why we keep only reviewed events: an analyst has confirmed the label. Point at the imbalance: this drives our choice of metrics and our use of class weights and SMOTE.')

S['eda-hour'] = ('tone', head('Exploration', 'Blasts keep working hours') + f'''
<div class="row">
<div class="fig">{img('hour','Histogram of events by local hour: earthquakes are flat across 24 hours, every blast type peaks between 10am and 3pm',1060,537)}</div>
<div class="col grow">
<div class="callout"><p class="big">99%</p><p>of quarry blasts happen in daytime, vs. <b>39%</b> of earthquakes</p></div>
<div class="callout"><p class="big">3%</p><p>of quarry blasts fall on a weekend, vs. <b>29%</b> of earthquakes</p></div>
</div>
</div>''' + foot(),
'Speaker: Ami. Earthquakes are spread evenly over 24 hours: nature does not keep a schedule. Every blast type peaks between roughly 10am and 3pm local time. We converted UTC timestamps to local solar time using longitude. Weekend share: quarry blasts 2.7%, earthquakes 28.5% (28.6% would be a perfectly uniform week).')

S['eda-depth'] = ('tone', head('Exploration', 'Blasts are shallow; magnitude barely separates them') + f'''
<div class="row">
<div class="fig">{img('depth','Box plots: earthquakes have a median depth of about 8 km, blasts sit at or above 0 km; magnitudes overlap except mining explosions',1100,494)}</div>
<div class="col grow">
<div class="callout"><p class="big">8.4 km</p><p>median earthquake depth</p></div>
<div class="callout"><p class="big">≤ 0 km</p><p>median blast depth (at or above the surface)</p></div>
</div>
</div>''' + foot(),
'Speaker: Ami. Depth is measured from sea level, so negative depth means above sea level, e.g. a quarry on a hillside. Magnitudes overlap almost completely (median ~1.3–1.4) except mining explosions (median 3.1). So no single feature is enough; we need models that combine them.')

S['prep'] = ('', head('Data preparation', 'From raw catalog to a model-ready table') + '''
<div class="cards" style="margin-top:16px">
<div class="card arrive"><p class="n">1</p><h3>Filter</h3><p>Reviewed events only, duplicates removed</p></div>
<div class="card arrive" style="--i:1"><p class="n">2</p><h3>Local time</h3><p>UTC → local solar time; hour and weekday as sin/cos cycles</p></div>
<div class="card arrive" style="--i:2"><p class="n">3</p><h3>Missing values</h3><p>32–42% missing in 5 columns: median fill plus "was missing" flags</p></div>
<div class="card arrive" style="--i:3"><p class="n">4</p><h3>Remove leaks</h3><p>Drop columns that reveal how the event was recorded</p></div>
<div class="card arrive" style="--i:4"><p class="n">5</p><h3>Split by time</h3><p>Train 2022–2023, test on all of 2024</p></div>
</div>
<p class="muted" style="width:1500px">A time-based split is stricter than a random one: the model must work on a future year it has never seen.</p>''' + foot(),
'Speaker: Saxi. Explain the cyclic encoding: hour 23 and hour 0 are neighbours, so we map the hour onto a circle with sine and cosine. Missing values: station counts, gap and error columns are empty for 32–42% of events; we fill with the median and add a flag so the model can use "missingness" itself. Step 4 sets up Disha\'s leakage slide later. Final table: 30 features.')

S['methods'] = ('', head('Methodology', 'Ten models, one fair comparison') + '''
<div class="row" style="align-items:stretch">
<div class="card"><p class="tag">From class</p><ul><li>Decision Tree (depth tuned by 3-fold CV)</li><li>k-Nearest Neighbours (k tuned)</li><li>Naive Bayes</li><li>Logistic Regression</li></ul></div>
<div class="card"><p class="tag">Beyond class</p><ul><li>Random Forest and XGBoost</li><li>SMOTE vs. class weights</li><li>Randomized hyper-parameter search</li><li>Decision-threshold tuning</li><li>SHAP explanations</li></ul></div>
</div>
<p><b>Metrics:</b> precision, recall and F1 on the blast class, plus PR-AUC. <span class="muted">Not accuracy.</span></p>''' + foot(),
'Speaker: Ami. All models share the same features, split and evaluation code, so the comparison is fair. Imbalance is handled with class weights (or SMOTE, which creates synthetic blast examples). Precision = of the events we flag as blasts, how many really are. Recall = of all real blasts, how many we catch. F1 balances both. PR-AUC summarises the precision-recall trade-off across all thresholds.')

S['results'] = ('', head('Results', 'Tree ensembles win clearly') + f'''
<div class="row">
<div class="fig">{img('cmp','Bar chart of F1 on the blast class for ten models, from XGBoost tuned with threshold at 0.966 down to Naive Bayes at 0.143',1060,536)}</div>
<div class="col grow">
<div class="callout"><p class="big">0.966</p><p>F1 for tuned XGBoost on 2024 data</p><p class="small muted">precision 0.962 · recall 0.970 · PR-AUC 0.987</p></div>
<p class="small">5-fold cross-validation gives the same ranking, with a spread of at most 0.004 for the tree models.</p>
</div>
</div>''' + foot(),
'Speaker: Ami. Best model from class: Decision Tree, F1 0.913. Beyond class: Random Forest 0.957, XGBoost 0.962, tuned XGBoost with a validated threshold 0.966. Linear and distance-based models fall far behind (0.55–0.59) and Naive Bayes fails (0.14). SMOTE vs. class weights made almost no difference for XGBoost (0.959 vs. 0.962). Threshold was chosen on a validation slice of training data, never on the test set.')

S['confusion'] = ('', head('Results', 'Simple models raise too many false alarms') + f'''
<div class="fig" style="padding:16px">{img('cbin','Three normalized confusion matrices: Logistic Regression, tuned Decision Tree and tuned XGBoost',1400,400)}</div>
<div class="cards">
<div class="card" style="padding:28px"><p><b>Logistic Regression:</b> catches 98.6% of blasts, but only 38% of its alarms are real.</p></div>
<div class="card" style="padding:28px"><p><b>Tuned XGBoost:</b> catches 97.0% of blasts, and 96% of its alarms are real.</p></div>
</div>''' + foot(),
'Speaker: Ami. Why do linear models fail? The boundary is a combination of conditions, like "shallow AND daytime AND near a known quarry". A single weighted sum of features cannot draw that boundary; trees can. With 2.3% blasts in the test set, even a 1.5% false-alarm rate on earthquakes swamps the real blasts, which is why precision collapses for the simple models.')

S['leakage'] = ('dark', head('Critical check', 'We caught the model cheating') + '''
<div class="row" style="align-items:flex-start">
<div class="col" style="width:720px">
<p>On a first run, SHAP ranked <b>depthError</b> as the #2 feature.</p>
<p>When an analyst fixes a blast's depth by hand, the network writes a placeholder error of <b>31.61 km</b>. 63–74% of blasts carry it.</p>
<p class="muted">We removed it, along with network and source codes. Those describe how an event was recorded, not the physics.</p>
</div>
<div class="col grow">
<table>
<tr><th style="width:68%">Features used (XGBoost)</th><th style="text-align:right">F1</th></tr>
<tr><td>+ leaky recording columns</td><td style="text-align:right">0.979</td></tr>
<tr class="hl"><td>Main, honest feature set</td><td style="text-align:right">0.961</td></tr>
<tr><td>No latitude / longitude</td><td style="text-align:right">0.928</td></tr>
<tr><td>No depth</td><td style="text-align:right">0.881</td></tr>
<tr><td>No depth, no location</td><td style="text-align:right">0.539</td></tr>
<tr><td>Time of day only</td><td style="text-align:right">0.148</td></tr>
</table>
</div>
</div>''' + foot(),
'Speaker: Disha. This is our most important slide for credibility. A model can look great by learning recording artefacts instead of real signal. We report the honest 0.961–0.966, not the inflated 0.979. Ablation rows show what each feature group contributes: removing depth costs 8 points of F1, removing depth and location together drops F1 to 0.54. Caveat: some blast depths themselves are analyst-fixed values, so part of depth\'s power may still come from recording practice.')

S['shap'] = ('tone', head('Explainability', 'What the model learned') + f'''
<div class="row">
<div class="fig">{img('shap','SHAP summary plot: depth has the largest impact, followed by longitude, latitude, hour of day and magnitude',600,584)}</div>
<div class="col grow">
<div class="cards" style="flex-direction:column;gap:20px">
<div class="card" style="padding:24px 32px"><p><b>1 · Depth:</b> blasts sit at or above the surface</p></div>
<div class="card" style="padding:24px 32px"><p><b>2 · Location:</b> quarries and mines don't move</p></div>
<div class="card" style="padding:24px 32px"><p><b>3 · Hour of day:</b> working hours</p></div>
<div class="card" style="padding:24px 32px"><p><b>4 · Magnitude:</b> mining blasts are larger</p></div>
</div>
<p class="small muted">Time alone scores F1 0.15: daytime earthquakes outnumber blasts 40 to 1. It only helps combined with depth and location.</p>
</div>
</div>''' + foot(),
'Speaker: Disha. Read the SHAP plot: each dot is one event; right = pushes toward "blast", left = toward "earthquake"; colour = feature value. Low depth (blue) pushes strongly toward blast. Key insight: the hour-of-day signal from slide 5 is real but not sufficient on its own, because 39% of 351k earthquakes also happen in daytime.')

S['errors'] = ('', head('Error analysis', 'Where the model still gets it wrong') + f'''
<div class="row">
<div class="fig">{img('err','Map of the lower 48 states showing false alarms and missed blasts, clustered in Washington, Oregon and Southern California',880,565)}</div>
<div class="col grow">
<div class="callout"><p class="big">190</p><p>errors out of 121,373 events in 2024: 107 false alarms and 83 missed blasts</p></div>
<p>Errors cluster in <b>Washington/Oregon</b> and <b>Southern California</b>, where quarries sit next to active faults.</p>
<p class="muted">63 of the 83 missed blasts are the more varied "explosion" type.</p>
</div>
</div>''' + foot(),
'Speaker: Disha. Grey dots are all blasts; red dots are earthquakes we wrongly called blasts; blue crosses are blasts we missed. The hardest cases are shallow, daytime earthquakes near quarries. A dataset of known quarry and mine locations would directly help here (see future work).')

S['multiclass'] = ('', head('Extension', 'Four classes: explosions are hardest') + f'''
<div class="row">
<div class="fig">{img('cmulti','Normalized four-class confusion matrix for XGBoost',620,585)}</div>
<div class="col grow">
<table>
<tr><th style="width:62%">Class (XGBoost)</th><th style="text-align:right">F1</th></tr>
<tr><td>Earthquake</td><td style="text-align:right">0.999</td></tr>
<tr><td>Mining explosion</td><td style="text-align:right">0.992</td></tr>
<tr><td>Quarry blast</td><td style="text-align:right">0.965</td></tr>
<tr><td>Explosion</td><td style="text-align:right">0.934</td></tr>
<tr class="hl"><td><b>Macro-F1</b></td><td style="text-align:right"><b>0.973</b></td></tr>
</table>
<p class="small muted">Random Forest scores almost the same macro-F1 (0.974).</p>
</div>
</div>''' + foot(),
'Speaker: Ami. Same features, now predicting the exact event type with balanced sample weights. Mining explosions are easiest: larger magnitude and specific locations. "Explosion" is a catch-all USGS label (construction, military, other), so it is the most varied and the hardest.')

S['conclusions'] = ('dark', head('Conclusions', 'What we found') + '''
<div class="cards" style="flex-wrap:wrap">
<div class="card" style="flex:1 1 700px"><p class="n">1</p><p>Natural and man-made events <b>can be separated</b> from catalog data alone: F1 0.966 on an unseen year.</p></div>
<div class="card" style="flex:1 1 700px"><p class="n">2</p><p><b>Tree ensembles beat class baselines</b>: the signal is a combination of depth, location and time.</p></div>
<div class="card" style="flex:1 1 700px"><p class="n">3</p><p><b>Imbalance needs the right metric</b>: accuracy hides failure; F1 and PR-AUC expose it.</p></div>
<div class="card" style="flex:1 1 700px"><p class="n">4</p><p><b>Check for leakage</b>: explainability found a placeholder value that inflated our score.</p></div>
</div>''' + foot(),
'Speaker: Disha. Summarise in one sentence per card. If short on time, emphasise points 1 and 4.')

S['future'] = ('', head('Future work', 'Where this could go next') + '''
<div class="cards">
<div class="card"><x-icon name="Globe" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Quarry locations</h3><p>Add distance to the nearest known mine or quarry as a second data source.</p></div>
<div class="card"><x-icon name="Activity" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Waveforms</h3><p>Blasts and quakes differ in frequency content: classify the raw signal.</p></div>
<div class="card"><x-icon name="Search" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Other regions</h3><p>Test whether the model transfers to other countries' catalogs.</p></div>
<div class="card"><x-icon name="Lightning" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Real time</h3><p>Flag likely blasts as events arrive, before analyst review.</p></div>
</div>''' + foot(),
'Speaker: Disha. Waveform analysis is how seismologists separate explosions from earthquakes physically (explosions produce relatively stronger P waves). Our model uses only catalog metadata, so adding waveforms is the natural next step.')

S['references'] = ('', head('References', 'Sources and tools') + '''
<ul class="small" style="font-size:24px">
<li>U.S. Geological Survey. <i>Earthquake Catalog (ComCat), FDSN Event Web Service.</i> earthquake.usgs.gov/fdsnws/event/1. Accessed November 2026.</li>
<li>Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. <i>Journal of Machine Learning Research</i>, 12, 2825–2830.</li>
<li>Chen, T. &amp; Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. <i>Proc. 22nd ACM SIGKDD</i>, 785–794.</li>
<li>Chawla, N. V. et al. (2002). SMOTE: Synthetic Minority Over-sampling Technique. <i>Journal of Artificial Intelligence Research</i>, 16, 321–357.</li>
<li>Lundberg, S. M. &amp; Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. <i>Advances in Neural Information Processing Systems 30</i>.</li>
<li>Breiman, L. (2001). Random Forests. <i>Machine Learning</i>, 45(1), 5–32.</li>
<li>Lemaître, G., Nogueira, F. &amp; Aridas, C. K. (2017). Imbalanced-learn. <i>Journal of Machine Learning Research</i>, 18(17), 1–5.</li>
</ul>
<p class="small muted">Code and notebooks: github.com/ami2307/CS513_FakeEarthquakes_Saxi_Ami_Disha</p>''' + foot(),
'Speaker: Saxi. No need to read these aloud; leave on screen briefly.')

S['thanks'] = ('dark cover', '''
<p class="kicker">Thank you</p>
<h1>Questions?</h1>
<p class="lead muted">Saxi · Ami · Disha</p>''',
'All three. Likely questions: Why not use accuracy? (imbalance). Why a time-based split? (realistic, no future data leaks into training). How do you know the labels are right? (analyst-reviewed only). Could the model be learning recording artefacts? (yes, which is why we ran the leakage experiment).')


# ===== v2: robustness + MSHA mine data (overrides) =====
S['data'] = ('', head('Data', 'Two public sources, joined by location') + """
<div class="row" style="align-items:stretch">
<div class="card" style="flex:1.25"><p class="tag">Source 1 · events</p><h3>USGS Earthquake Catalog</h3>
<ul class="small" style="font-size:26px"><li>359,391 analyst-reviewed events, 2022–2024, US region</li><li>Time, location, depth, magnitude, station and error statistics</li><li>Pulled from the API with our own script (20,000-row limit per call)</li></ul>
<table style="font-size:26px;margin-top:8px">
<tr><th style="width:55%">Class</th><th style="text-align:right">Events</th><th style="text-align:right">Share</th></tr>
<tr><td>Earthquake</td><td style="text-align:right">351,370</td><td style="text-align:right">97.8%</td></tr>
<tr class="hl"><td>Blasts (3 types)</td><td style="text-align:right">8,021</td><td style="text-align:right">2.2%</td></tr>
</table></div>
<div class="card"><p class="tag">Source 2 · context</p><h3>MSHA mine registry</h3>
<ul class="small" style="font-size:26px"><li>47,123 US mines with coordinates and type (U.S. Dept. of Labor)</li><li>12,141 operating surface mines</li><li>Joined to each event as distance to the nearest mine</li></ul>
<p class="small muted">Median distance to a surface mine: <b>3 km</b> for quarry blasts, <b>34 km</b> for earthquakes.</p></div>
</div>""" + foot(),
'Speaker: Saxi. Two real-world sources, neither a pre-packaged dataset. The USGS catalog gives the events and the label; only analyst-reviewed events are kept so labels are verified. The MSHA (Mine Safety and Health Administration) registry lists every US mine; we compute, for each event, the distance to the nearest operating surface mine, the number of surface mines within 10 km, and the distance to the nearest underground mine. Imbalance: a model that always says "earthquake" is 97.8% accurate and useless, which drives our choice of metrics.')

S['eda-depth'] = ('tone', head('Exploration', 'Blasts are shallow; magnitude barely separates them') + f"""
<div class="row">
<div class="fig">{img('depth','Box plots: earthquakes have a median depth of about 8 km, blasts sit at or above 0 km; magnitudes overlap except mining explosions',1140,456)}</div>
<div class="col grow">
<div class="callout"><p class="big">8.4 km</p><p>median earthquake depth</p></div>
<div class="callout"><p class="big">≤ 0 km</p><p>median blast depth. Keep this in mind for slide 11.</p></div>
</div>
</div>""" + foot(),
'Speaker: Ami. Depth is measured from sea level, so negative depth means above sea level, e.g. a quarry on a hillside. Magnitudes overlap almost completely (median about 1.3–1.4) except mining explosions (median 3.1). The depth difference looks like a perfect separator. Disha will show on slide 11 why it is too good to be true.')

S['prep'] = ('', head('Data preparation', 'From two raw sources to one model-ready table') + """
<div class="cards" style="margin-top:16px">
<div class="card arrive"><p class="n">1</p><h3>Clean</h3><p>Reviewed events only; 32–42% missing in 5 columns: median fill plus "was missing" flags</p></div>
<div class="card arrive" style="--i:1"><p class="n">2</p><h3>Local time</h3><p>UTC → local solar time; hour and weekday as sin/cos cycles</p></div>
<div class="card arrive" style="--i:2"><p class="n">3</p><h3>Mine distances</h3><p>Nearest surface and underground mine, and mines within 10 km (BallTree, haversine)</p></div>
<div class="card arrive" style="--i:3"><p class="n">4</p><h3>Remove leaks</h3><p>Drop columns that reveal how the event was recorded</p></div>
<div class="card arrive" style="--i:4"><p class="n">5</p><h3>Split by time</h3><p>Train 2022–2023, test on all of 2024</p></div>
</div>
<p class="muted" style="width:1500px">A time-based split is stricter than a random one: the model must work on a future year it has never seen.</p>""" + foot(),
'Speaker: Saxi. Cyclic encoding: hour 23 and hour 0 are neighbours, so the hour goes onto a circle with sine and cosine. Mine distances use a BallTree with the haversine (great-circle) metric, which handles 359k events against 12k mines in seconds. Step 4 sets up slide 11. Final table: 23 catalog features plus 3 mine features.')

S['sample'] = ('', head('Sample data', 'What one row of the data looks like') + """
<p class="muted" style="margin-top:8px">Four real reviewed events from March 2024 (USGS catalog). The full table has one row like this per event, 359,391 rows in all.</p>
<table style="font-size:28px;margin-top:16px">
<tr><th style="width:30%;text-align:left">Place</th><th style="text-align:left">Type (label)</th><th style="text-align:right">Local time</th><th style="text-align:right">Depth (km)</th><th style="text-align:right">Magnitude</th><th style="text-align:right">Depth error (km)</th></tr>
<tr><td>8 km NW of Prague, Oklahoma</td><td>earthquake</td><td style="text-align:right">17:43</td><td style="text-align:right">4.82</td><td style="text-align:right">0.43</td><td style="text-align:right">0.20</td></tr>
<tr class="hl"><td>5 km E of Butte, Montana</td><td>quarry blast</td><td style="text-align:right">11:30</td><td style="text-align:right">−2.00</td><td style="text-align:right">1.27</td><td style="text-align:right">31.61</td></tr>
<tr class="hl"><td>6 km WSW of Dayton, Washington</td><td>explosion</td><td style="text-align:right">14:26</td><td style="text-align:right">−0.50</td><td style="text-align:right">1.44</td><td style="text-align:right">31.61</td></tr>
<tr class="hl"><td>20 km ESE of Wright, Wyoming</td><td>mining explosion</td><td style="text-align:right">13:08</td><td style="text-align:right">0.00</td><td style="text-align:right">3.10</td><td style="text-align:right">1.26</td></tr>
</table>
<p class="small muted" style="margin-top:20px">22 raw columns per event (time, location, depth, magnitude, station counts, error estimates, network). Local time is solar time computed from longitude. Sample file: data/sample/usgs_sample_2024.csv</p>""" + foot(),
'Speaker: Saxi. One real example of each class. Point out three things the audience will see again: the blasts happen around midday, their depth is at or above sea level, and two of them carry the same odd depth error of 31.61 km. That number comes back on slide 11. The label is the USGS "type" column, set by an analyst.')

S['results'] = ('', head('Results', 'Tree ensembles win clearly') + f"""
<div class="row">
<div class="fig">{img('cmp','Bar chart of F1 on the blast class for ten models, from XGBoost tuned with threshold at 0.966 down to Naive Bayes at 0.143',1060,515)}</div>
<div class="col grow">
<div class="callout"><p class="big">0.966</p><p>F1 for tuned XGBoost on 2024 data</p><p class="small muted">precision 0.962 · recall 0.970</p></div>
<p class="small">5-fold cross-validation gives the same ranking (spread ≤ 0.004 for tree models). <b>But this uses depth: see next slide.</b></p>
</div>
</div>""" + foot(),
'Speaker: Ami. Best model from class: Decision Tree, F1 0.913. Beyond class: Random Forest 0.957, XGBoost 0.962, tuned XGBoost with a validated threshold 0.966. Linear and distance-based models fall far behind (0.55–0.59): the boundary is a combination like "shallow AND daytime AND near a quarry", which a weighted sum cannot draw. Logistic Regression catches 98.6% of blasts but only 38% of its alarms are real (backup slide). SMOTE vs. class weights made almost no difference for XGBoost. Hand over: "Disha will now show why 0.966 is too optimistic."')

S['leakage'] = ('dark', head('Critical check', 'We caught the model cheating, twice') + f"""
<div class="row" style="align-items:flex-start">
<div class="col" style="width:700px">
<div class="callout"><p><b>Leak 1: depth error.</b> When an analyst sets a depth by hand, the network writes a placeholder error of 31.61 km. We removed that column.</p></div>
<div class="callout"><p><b>Leak 2: depth itself.</b> Analysts set the depth by hand for 98% of blasts. The depth is written <i>after</i> they decide it's a blast.</p></div>
<p class="muted">On the 32 blasts in 2024 with a computed depth, the depth model catches only <b>13</b>.</p>
</div>
<div class="fig grow" style="padding:16px">{img('fixed','Bar chart: 9% of earthquakes but 97 to 100% of each blast type have an analyst-set depth',860,348)}</div>
</div>""" + foot(),
'Speaker: Disha. Most important slide for credibility. First run: SHAP ranked depthError #2. It was a placeholder (31.61 km) on most blasts, so we removed it. Digging further: 98% of blasts have a hand-set depth (placeholder error or a whole-number depth) vs. 9% of earthquakes. So the depth-based 0.966 is fine for cleaning an already-reviewed catalog, but not for screening new events before review. Test: of 32 blasts in 2024 whose depth was actually computed, the depth model catches 13 (41%); the no-depth model with mine data catches 25 (78%). Next slide: what happens without depth.')

S['mines'] = ('tone', head('Without depth', 'Mine locations rescue the honest model') + f"""
<div class="row">
<div class="fig">{img('mines','Grouped bars of F1 without depth: 0.88 to 0.92 on 2024, 0.64 to 0.72 in unseen regions, 0.54 to 0.86 without coordinates, 0.43 to 0.65 unseen regions without coordinates',1080,533)}</div>
<div class="col grow">
<div class="callout"><p class="big">0.92</p><p>F1 on 2024 with no depth, using mine distances</p></div>
<div class="callout"><p class="big">+0.32</p><p>F1 gained from mine data when coordinates are removed</p></div>
</div>
</div>""" + foot(),
'Speaker: Disha. Two tests. (1) 2024 test year. (2) Unseen regions: the map is cut into 2x2 degree blocks (about 200 km) and whole blocks are held out with 5-fold GroupKFold, so the model cannot memorise a quarry it has already seen. Without depth, catalog-only F1 is 0.88 on 2024 and 0.64 in unseen regions. Adding MSHA mine distances: 0.92 and 0.72. With coordinates removed too, mine data lifts F1 from 0.54 to 0.86: distance to a mine carries the location signal in a form that transfers. Honest summary: about 0.92 on known regions, about 0.72 in new ones.')

S['shap'] = ('', head('Explainability', 'What the honest model learned') + f"""
<div class="row">
<div class="fig">{img('shapH','SHAP summary for the no-depth model: distance to surface mine has the largest impact, then longitude, latitude and hour of day',880,554)}</div>
<div class="col grow">
<div class="cards" style="flex-direction:column;gap:20px">
<div class="card" style="padding:24px 32px"><p><b>1 · Distance to a surface mine</b></p></div>
<div class="card" style="padding:24px 32px"><p><b>2 · Location</b> (longitude, latitude)</p></div>
<div class="card" style="padding:24px 32px"><p><b>3 · Hour of day</b></p></div>
<div class="card" style="padding:24px 32px"><p><b>4 · Location quality</b> (horizontal error)</p></div>
</div>
<p class="small muted">Time alone scores F1 0.15. It only helps combined with place.</p>
</div>
</div>""" + foot(),
'Speaker: Disha. SHAP for the no-depth + mines model. Each dot is one event; right pushes toward "blast", left toward "earthquake"; orange = high feature value, blue = low. Our second data source is now the single most important feature. Hour of day: midday values push toward blast. Why time alone fails: 39% of 351k earthquakes also happen in daytime, so daytime earthquakes outnumber blasts 40 to 1.')

S['conclusions'] = ('dark', head('Conclusions', 'What we found') + """
<div class="cards" style="flex-wrap:wrap">
<div class="card" style="flex:1 1 700px"><p class="n">1</p><p>Blasts <b>can be separated</b> from earthquakes: F1 0.97 on reviewed catalogs, <b>0.92 before review</b> (no depth).</p></div>
<div class="card" style="flex:1 1 700px"><p class="n">2</p><p><b>Tree ensembles beat class baselines</b>: the signal is a combination of place, time and depth.</p></div>
<div class="card" style="flex:1 1 700px"><p class="n">3</p><p><b>A second data source matters most</b>: mine distances add up to 0.32 F1 and help in new regions.</p></div>
<div class="card" style="flex:1 1 700px"><p class="n">4</p><p><b>Check for leakage</b>: SHAP exposed two analyst labels hiding in the features.</p></div>
</div>""" + foot(),
'Speaker: Ami. One sentence per card. If short on time, emphasise points 1 and 4. Be clear about which number answers which question: 0.97 for an already-reviewed catalog, 0.92 for screening new events, about 0.72 in regions the model has never seen.')

S['future'] = ('', head('Future work', 'Where this could go next') + """
<div class="cards">
<div class="card"><x-icon name="Activity" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Waveforms</h3><p>Blasts and quakes differ in frequency content: classify the raw signal.</p></div>
<div class="card"><x-icon name="Clock" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Automatic depths</h3><p>Test on the computed, pre-review depths to use depth honestly.</p></div>
<div class="card"><x-icon name="Globe" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Other countries</h3><p>Check whether the model transfers to other national catalogs.</p></div>
<div class="card"><x-icon name="Database" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Mine activity</h3><p>Add production and blasting schedules, not only mine locations.</p></div>
</div>""" + foot(),
'Speaker: Ami. Quick, about 20 seconds. Waveform analysis is how seismologists separate explosions physically (explosions produce relatively stronger P waves). Automatic depths: the pre-review solution has a computed depth for every event, which would let depth be used without the analyst leak.')

S['references'] = ('', head('References', 'Sources and tools') + """
<ul class="small" style="font-size:24px">
<li>U.S. Geological Survey. <i>Earthquake Catalog (ComCat), FDSN Event Web Service.</i> earthquake.usgs.gov/fdsnws/event/1. Accessed Nov. 2026.</li>
<li>U.S. Department of Labor, Mine Safety and Health Administration. <i>Mines data set</i>, Open Government Data. arlweb.msha.gov/OpenGovernmentData. Accessed Nov. 2026.</li>
<li>Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. <i>JMLR</i>, 12, 2825–2830.</li>
<li>Chen, T. &amp; Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. <i>Proc. 22nd ACM SIGKDD</i>, 785–794.</li>
<li>Chawla, N. V. et al. (2002). SMOTE: Synthetic Minority Over-sampling Technique. <i>JAIR</i>, 16, 321–357.</li>
<li>Lundberg, S. M. &amp; Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. <i>NeurIPS 30</i>.</li>
<li>Breiman, L. (2001). Random Forests. <i>Machine Learning</i>, 45(1), 5–32.</li>
<li>Lemaître, G., Nogueira, F. &amp; Aridas, C. K. (2017). Imbalanced-learn. <i>JMLR</i>, 18(17), 1–5.</li>
</ul>
<p class="small muted">Code and notebooks: github.com/ami2307/CS513_FakeEarthquakes_Saxi_Ami_Disha</p>""" + foot(),
'Speaker: Saxi. No need to read these aloud; leave on screen briefly.')

# Backup slides (hidden): restyled images
S['confusion'] = ('', head('Backup', 'Simple models raise too many false alarms') + f"""
<div class="fig" style="padding:16px">{img('cbin','Three normalized confusion matrices: Logistic Regression, tuned Decision Tree and tuned XGBoost',1500,409)}</div>
<div class="cards">
<div class="card" style="padding:28px"><p><b>Logistic Regression:</b> catches 98.6% of blasts, but only 38% of its alarms are real.</p></div>
<div class="card" style="padding:28px"><p><b>Tuned XGBoost:</b> catches 97.0% of blasts, and 96% of its alarms are real.</p></div>
</div>""" + foot(),
'BACKUP SLIDE (hidden; unhide if asked why Logistic Regression scores so low). Speaker: Ami. The boundary is a combination of conditions, which a single weighted sum cannot draw. With 2.3% blasts in the test set, even a 1.5% false-alarm rate on earthquakes swamps the real blasts.')
S['errors'] = ('', head('Backup', 'Where the depth model still gets it wrong') + f"""
<div class="row">
<div class="fig">{img('err','Map of the lower 48 states showing false alarms and missed blasts, clustered in Washington, Oregon and Southern California',960,574)}</div>
<div class="col grow">
<div class="callout"><p class="big">190</p><p>errors out of 121,373 events in 2024: 107 false alarms, 83 missed blasts</p></div>
<p>Errors cluster where quarries sit next to active faults: Washington/Oregon and Southern California.</p>
</div>
</div>""" + foot(),
'BACKUP SLIDE (hidden). Speaker: Disha. Orange dots: earthquakes called blasts; blue crosses: missed blasts; grey: all blasts. 63 of the 83 missed blasts are the varied "explosion" type.')
S['multiclass'] = ('', head('Backup', 'Four classes: explosions are hardest') + f"""
<div class="row">
<div class="fig">{img('cmulti','Normalized four-class confusion matrix for XGBoost',600,591)}</div>
<div class="col grow">
<table>
<tr><th style="width:62%">Class (XGBoost)</th><th style="text-align:right">F1</th></tr>
<tr><td>Earthquake</td><td style="text-align:right">0.999</td></tr>
<tr><td>Mining explosion</td><td style="text-align:right">0.992</td></tr>
<tr><td>Quarry blast</td><td style="text-align:right">0.965</td></tr>
<tr><td>Explosion</td><td style="text-align:right">0.934</td></tr>
<tr class="hl"><td><b>Macro-F1</b></td><td style="text-align:right"><b>0.973</b></td></tr>
</table>
</div>
</div>""" + foot(),
'BACKUP SLIDE (hidden). Speaker: Ami. Same catalog features (with depth), predicting the exact type with balanced sample weights. Mining explosions are easiest (larger magnitude); "explosion" is a catch-all label and the hardest.')

# ===== v3: prior work on the problem slide, references in two columns =====
S['problem'] = ('dark', '<div class="head"><p class="kicker">Problem statement</p><h2>Given only what the network records, is an event natural or man-made?</h2></div>\n<div class="cards">\n<div class="card arrive"><p class="n">01</p><h3>Cleaner catalogs</h3><p>Blasts mixed into the earthquake record can distort seismic hazard studies.</p></div>\n<div class="card arrive" style="--i:1"><p class="n">02</p><h3>Analyst time</h3><p>Thousands of events a year are reviewed and labelled by hand.</p></div>\n<div class="card arrive" style="--i:2"><p class="n">03</p><h3>Explosion monitoring</h3><p>Telling explosions from quakes is the same question behind nuclear test detection.</p></div>\n</div>\n<p class="muted" style="font-size:26px;margin-top:8px"><b>Prior work:</b> day-vs-night ratio maps that filter blasts out of catalogs (Wiemer &amp; Baer, 2000) and waveform classifiers using signal energy or spectrograms (Kortström et al., 2016; Linville et al., 2019).<br><b>Our angle:</b> label each event from catalog fields plus public mine locations only, with no waveforms, tested on a future year and on unseen regions. Binary task: natural (0) vs. man-made (1); extension: 4 classes.</p><div class="footer"><p>Fake Earthquakes · CS513 Final Project</p><p class="num"></p></div>',
'Speaker: Saxi. State the problem precisely: input = the catalog record (time, location, depth, magnitude, station and error statistics); output = natural or man-made. Explain the three reasons it matters. Mention we also built a 4-class version: earthquake, quarry blast, explosion, mining explosion. Prior work, one sentence each: Wiemer and Baer (2000) flag whole regions where too many events happen in daytime and remove them from the catalog; Kortström et al. (2016) and Linville et al. (2019) classify single events from the recorded waveforms (an SVM on signal energy, and deep networks on spectrograms, above 98% agreement with analysts). Our difference: we classify each event using only the catalog record that anyone can download, plus a public mine registry, and we test honestly on a future year and on regions the model has never seen.')
S['references'] = ('', '<div class="head"><p class="kicker">References</p><h2>Sources and tools</h2></div>\n<div style="display:grid;grid-template-columns:1fr 1fr;gap:56px"><div><h3 style="font-size:28px;margin-bottom:12px">Data and prior work</h3><ul class="small" style="font-size:24px;line-height:1.3"><li>U.S. Geological Survey. <i>Earthquake Catalog (ComCat), FDSN Event Web Service.</i> earthquake.usgs.gov/fdsnws/event/1. Accessed Nov. 2026.</li><li>U.S. Dept. of Labor, MSHA. <i>Mines data set</i>, Open Government Data. arlweb.msha.gov/OpenGovernmentData. Accessed Nov. 2026.</li><li>Wiemer, S. &amp; Baer, M. (2000). Mapping and removing quarry blast events from seismicity catalogs. <i>BSSA</i>, 90(2), 525–530.</li><li>Kortström, J., Uski, M. &amp; Tiira, T. (2016). Automatic classification of seismic events within a regional seismograph network. <i>Computers &amp; Geosciences</i>. doi:10.1016/j.cageo.2015.11.006</li><li>Linville, L., Pankow, K. &amp; Draelos, T. (2019). Deep learning models augment analyst decisions for event discrimination. <i>Geophysical Research Letters</i>, 46(7). doi:10.1029/2018GL081119</li></ul></div><div><h3 style="font-size:28px;margin-bottom:12px">Methods and tools</h3><ul class="small" style="font-size:24px;line-height:1.3"><li>Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. <i>JMLR</i>, 12, 2825–2830.</li><li>Chen, T. &amp; Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. <i>Proc. 22nd ACM SIGKDD</i>, 785–794.</li><li>Breiman, L. (2001). Random Forests. <i>Machine Learning</i>, 45(1), 5–32.</li><li>Chawla, N. V. et al. (2002). SMOTE: Synthetic Minority Over-sampling Technique. <i>JAIR</i>, 16, 321–357.</li><li>Lemaître, G., Nogueira, F. &amp; Aridas, C. K. (2017). Imbalanced-learn. <i>JMLR</i>, 18(17), 1–5.</li><li>Lundberg, S. M. &amp; Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. <i>NeurIPS 30</i>.</li></ul></div></div>\n<p class="small muted">Code and notebooks: github.com/ami2307/CS513_FakeEarthquakes_Saxi_Ami_Disha</p><div class="footer"><p>Fake Earthquakes · CS513 Final Project</p><p class="num"></p></div>',
'Speaker: Saxi. No need to read these aloud; leave on screen briefly.')

# ===== v4: balanced speakers (prep: Ami, conclusions: Disha, future: Saxi) =====
S['prep'] = ('', '<div class="head"><p class="kicker">Data preparation</p><h2>From two raw sources to one model-ready table</h2></div>\n<div class="cards" style="margin-top:16px">\n<div class="card arrive"><p class="n">1</p><h3>Clean</h3><p>Reviewed events only; 32–42% missing in 5 columns: median fill plus "was missing" flags</p></div>\n<div class="card arrive" style="--i:1"><p class="n">2</p><h3>Local time</h3><p>UTC → local solar time; hour and weekday as sin/cos cycles</p></div>\n<div class="card arrive" style="--i:2"><p class="n">3</p><h3>Mine distances</h3><p>Nearest surface and underground mine, and mines within 10 km (BallTree, haversine)</p></div>\n<div class="card arrive" style="--i:3"><p class="n">4</p><h3>Remove leaks</h3><p>Drop columns that reveal how the event was recorded</p></div>\n<div class="card arrive" style="--i:4"><p class="n">5</p><h3>Split by time</h3><p>Train 2022–2023, test on all of 2024</p></div>\n</div>\n<p class="muted" style="width:1500px">A time-based split is stricter than a random one: the model must work on a future year it has never seen.</p><div class="footer"><p>Fake Earthquakes · CS513 Final Project</p><p class="num"></p></div>',
'Speaker: Ami. Cyclic encoding: hour 23 and hour 0 are neighbours, so the hour goes onto a circle with sine and cosine. Mine distances use a BallTree with the haversine (great-circle) metric, which handles 359k events against 12k mines in seconds. Step 4 sets up slide 11. Final table: 23 catalog features plus 3 mine features.')
S['conclusions'] = ('dark', '<div class="head"><p class="kicker">Conclusions</p><h2>What we found</h2></div>\n<div class="cards" style="flex-wrap:wrap">\n<div class="card" style="flex:1 1 700px"><p class="n">1</p><p>Blasts <b>can be separated</b> from earthquakes: F1 0.97 on reviewed catalogs, <b>0.92 before review</b> (no depth).</p></div>\n<div class="card" style="flex:1 1 700px"><p class="n">2</p><p><b>Tree ensembles beat class baselines</b>: the signal is a combination of place, time and depth.</p></div>\n<div class="card" style="flex:1 1 700px"><p class="n">3</p><p><b>A second data source matters most</b>: mine distances add up to 0.32 F1 and help in new regions.</p></div>\n<div class="card" style="flex:1 1 700px"><p class="n">4</p><p><b>Check for leakage</b>: SHAP exposed two analyst labels hiding in the features.</p></div>\n</div><div class="footer"><p>Fake Earthquakes · CS513 Final Project</p><p class="num"></p></div>',
'Speaker: Disha. One sentence per card. If short on time, emphasise points 1 and 4. Be clear about which number answers which question: 0.97 for an already-reviewed catalog, 0.92 for screening new events, about 0.72 in regions the model has never seen.')
S['future'] = ('', '<div class="head"><p class="kicker">Future work</p><h2>Where this could go next</h2></div>\n<div class="cards">\n<div class="card"><x-icon name="Activity" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Waveforms</h3><p>Blasts and quakes differ in frequency content: classify the raw signal.</p></div>\n<div class="card"><x-icon name="Clock" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Automatic depths</h3><p>Test on the computed, pre-review depths to use depth honestly.</p></div>\n<div class="card"><x-icon name="Globe" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Other countries</h3><p>Check whether the model transfers to other national catalogs.</p></div>\n<div class="card"><x-icon name="Database" style="color:#C2501E;width:56px;height:56px"></x-icon><h3>Mine activity</h3><p>Add production and blasting schedules, not only mine locations.</p></div>\n</div><div class="footer"><p>Fake Earthquakes · CS513 Final Project</p><p class="num"></p></div>',
'Speaker: Saxi. Quick, about 25 seconds. Waveform analysis is how seismologists separate explosions physically (explosions produce relatively stronger P waves). Automatic depths: the pre-review solution has a computed depth for every event, which would let depth be used without the analyst leak.')

ORDER = ['cover','hook','problem','data','sample','eda-hour','eda-depth','prep','methods','results','leakage','mines','shap','conclusions','future','references','thanks','confusion','errors','multiclass']
HIDDEN = {'confusion','errors','multiclass'}
S = {k: S[k] for k in ORDER}

order = list(S.keys())
os.makedirs(f'{D}/project/slides', exist_ok=True)
for sid, (cls, body, notes) in S.items():
    c = f' class="{cls}"' if cls else ''
    h = ' hidden' if sid in HIDDEN else ''
    open(f'{D}/project/slides/{sid}.html','w').write(f'<section id="{sid}"{c} data-transition="fade"{h}>\n{body.strip()}\n<aside>{notes}</aside>\n</section>\n')
deck = {"v":5,"createdOnFiles":{"v":1,"at":datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')},"lists":"css",
  "format":{"v":1,"shared":["project/deck.css"]},"title":"Fake Earthquakes – CS513 Final Presentation","order":order,"cover":"cover",
  "sections":{"s1":{"description":"Intro: the problem and the data","start":"cover"},
              "s2":{"description":"Exploration and preparation","start":"eda-hour"},
              "s3":{"description":"Models and results","start":"methods"},
              "s4":{"description":"Leakage, the second data source and explainability","start":"leakage"},
              "s5":{"description":"Conclusions and references","start":"conclusions"},
              "s6":{"description":"Backup slides (hidden)","start":"confusion"}},
  "faces":{"inter":{"family":"Inter","href":"https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400..700;1,400..700&display=swap"},
           "space-grotesk":{"family":"Space Grotesk","href":"https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400..700&display=swap"}},
  "designSystems":[]}
json.dump(deck, open(f'{D}/project/deck.json','w'), indent=1)
print(len(order), order)
