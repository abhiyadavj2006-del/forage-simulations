# BA Data Science — Task 2 Build Notes
**"Predicting customer buying behaviour"** — British Airways Data Science simulation
Built 19 Nov 2026 (evening). Deliverable: `task2-presentation.pptx` (single slide, from the provided template).

## Inputs
- `customer_booking.csv` — 3,146,444 bytes, downloaded from the Task 2 page (browser download).
  NOTE: the task description listed 21 columns, but the real file has only **14 columns**.
  The `wants_*` add-on columns present are only `wants_extra_baggage`,
  `wants_preferred_seat`, `wants_in_flight_meals` — the other add-ons named in the
  task (onsite parking, cancellation/travel insurance, immigration assistance,
  hotel, car hire, taxi, lounges) are NOT in the file.
- `task2-template.pptx` — 61,674 bytes, 2 slides (title + RESULTS). The title slide
  was removed so the deliverable is exactly **one slide** (the RESULTS slide, design kept).

## Data — shape and cleaning
- Raw: **50,000 rows × 14 columns**. Target `booking_complete`: 1 = completed (7,478 / 14.96%),
  0 = not completed (42,522 / 85.04%). Strong class imbalance.
- Missing values: **0 in every column** — no imputation was actually needed
  (median/most-frequent imputers were in the pipeline as a safety net only).
- **719 exact duplicate rows removed** → **49,281 rows** used for modelling.
- Encoding quirk: the CSV is not UTF-8 (byte 0xe9, accented names) — read with `encoding="latin-1"`.
- Features used (13): numeric `num_passengers, purchase_lead, length_of_stay, flight_hour,
  flight_duration`; binary flags `wants_extra_baggage, wants_preferred_seat, wants_in_flight_meals`;
  categoricals `sales_channel (2), trip_type (3), flight_day (7), route (799), booking_origin (104)`.
  Categoricals one-hot encoded (rare levels grouped, `min_frequency=10`).
- Split: stratified 80/20 → train 39,424 / test 9,857 (train positive rate 15.0%, test 14.99%).

## Models tried (all with 5-fold CV on the train set + held-out test)
| Model | CV accuracy | CV precision | CV recall | CV F1 | CV ROC-AUC | Test acc | Test prec | Test rec | Test F1 | Test AUC |
|---|---|---|---|---|---|---|---|---|---|---|
| RandomForest (300 trees, min_samples_leaf=2) | 0.8503 | 0.5604 | 0.0152 | 0.0295 | 0.7894 | **0.8507** | **0.5833** | **0.0142** | **0.0277** | **0.7811** |
| Logistic regression (baseline) | 0.8488 | 0.4757 | 0.0705 | 0.1226 | 0.7852 | 0.8504 | 0.5068 | 0.0758 | 0.1318 | 0.7794 |
| RF class-weighted (balanced_subsample) | — | — | — | — | — | 0.7542 | 0.3303 | 0.6225 | 0.4316 | 0.7825 |

- RandomForest test confusion matrix [[TN 8,364, FP 15], [FN 1,457, TP 21]]:
  only 36 positive predictions out of 9,857 test rows; it caught **21 of 1,478 real completions**.
- Threshold tuning (balanced RF, threshold chosen on train out-of-fold predictions):
  best threshold was **0.50 (F1 0.4438)** — the default threshold was already optimal.
- HistGradientBoosting was tried as a reference but failed on the sparse one-hot input
  (needs dense arrays); not pursued — the balanced RF already showed the performance ceiling.
- The honest headline: **accuracy ≈ the 85.0% majority rate**. Predicting "no booking" for
  everyone scores 85.0% accuracy, so accuracy is meaningless here. The model does rank
  customers (ROC-AUC 0.78 in every model), but at the default threshold it is nearly
  useless at finding actual buyers.

## Feature importances (RandomForest, chosen model)
| Feature | Importance | What it means |
|---|---|---|
| Route — all 799 routes combined | 0.283 | Route is the biggest driver as a group, but split across 799 routes; no single route dominates (top single route PEN–TPE 0.019). Specific origin–destination pairs behave very differently. |
| purchase_lead (days before flight) | 0.091 | How far ahead the customer books is the strongest single signal. |
| booking_origin: Malaysia | 0.089 | Customers booking from Malaysia complete far more/less often than average (origin matters). |
| length_of_stay (days) | 0.087 | Trip length separates completers from browsers. |
| flight_hour | 0.071 | Time of day of the flight carries signal. |
| booking_origin: Australia | 0.068 | Second-biggest origin effect (Australia is the largest origin, 17,872 customers). |
| flight_duration (hrs) | 0.041 | Longer flights behave differently from short ones. |
| num_passengers | 0.029 | Group size matters a little. |
| wants_extra_baggage | 0.021 | Add-on intent is a weak signal. |
| wants_in_flight_meals | 0.019 | Add-on intent is a weak signal. |
| wants_preferred_seat | 0.019 | Add-on intent is a weak signal. |
| booking_origin: Indonesia | 0.013 | Smaller origin effect. |

Note: the three `wants_*` add-on flags are all weak (0.019–0.021) — stated interest in
extras does not predict completion. The top single features are all about the trip itself
(when/how far ahead, where from, how long, which route), not about add-ons.

## Deployment recommendation (as on the slide)
**Do NOT deploy the default model to production.** It catches only 1.4% of real completions,
so as an automated decision tool it would miss almost every buyer while looking "85% accurate".
The signal is real but limited (ROC-AUC 0.78 across all models — the features cap out there).
The class-weighted version (recall 62%, precision 33%, F1 0.43) is the best achievable with
this data, and even it would flag two non-buyers for every real buyer. Recommendation:
use the balanced model only as a **ranking/prioritisation pilot** (e.g. which browsers to
nudge with an offer), and only after adding richer features — fare paid/quoted, search and
browsing history, loyalty/Frequent Flyer status — plus a cost–benefit check on false
positives before any automated deployment.

## Exact numbers shown on the slide
- "Data: 49,281 customers (50,000 rows; 719 exact duplicates removed; no missing values).
  Only 15.0% completed a booking. Features: 5 numeric, 3 add-on flags, 5 categoricals
  (route = 799 values, one-hot encoded; rare levels grouped)."
- "Model: RandomForest, 300 trees (chosen for non-linear patterns), vs a logistic-regression
  baseline. 80/20 stratified split + 5-fold cross-validation. A class-weighted RandomForest
  was also tested."
- "Test results — RandomForest: accuracy 85.1%, precision 58%, recall 1.4%, F1 0.03,
  ROC-AUC 0.78. Logistic baseline: accuracy 85.0%, recall 7.6%, F1 0.13, AUC 0.78.
  Accuracy is ~the 85% majority rate."
- Chart (native bar chart, BA blue): Route (799 routes, combined) 0.282; Purchase lead 0.091;
  Booking origin: Malaysia 0.089; Length of stay 0.087; Flight hour 0.071;
  Booking origin: Australia 0.068; Flight duration 0.041; No. of passengers 0.029.
- "Do NOT deploy as-is: the model catches only 21 of 1,478 real completions. A class-weighted
  version lifts recall to 62% (precision 33%, F1 0.43) — use it only as a ranking pilot,
  after adding fare, search and loyalty features."

## Files
- `task2-presentation.pptx` (20,436 bytes) — the deliverable. Verified by python-pptx
  round-trip: exactly 1 slide, 1 chart, all five required sections present.
  (One build fix: deleting the template's title slide must also drop its relationship,
  otherwise the saved file contains a duplicate slide1.xml — fixed and re-verified.)
- `task2-analysis.py` — main exploration + modelling script (RF + LR, CV, test metrics, importances).
- `task2-metrics.json` — all metrics incl. the supplementary balanced-RF run.
- `task2-build-slide.py` — slide builder (template → filled single slide + chart).
- `customer_booking.csv`, `task2-template.pptx` — inputs, copied from the browser downloads.

## Status
Built + verified locally 19 Nov 2026. **NOT submitted to Forage** — upload, survey and
quiz are the parent agent's steps. Task 2 was unlocked by the Task 1 submission
(19 Nov 21:40 IST, "Submission complete, great work!").
