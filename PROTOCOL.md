# Calibrated Reentry Forecasting for Uncontrolled Low Earth Orbit Objects

**Research Protocol (v6, aero-first)**
Category: Physical Science and Engineering. Project type: Engineering with Data Analysis.
Protocol amendments are logged in Section 6.3 (items 1 to 5), Section 6.5 (items 1 to 12), and Section 6.6 (items 25 to 44).

This protocol is binding. Every threshold, rule, and metric below is written and dated before the results it governs are seen. Deviations are logged in the project notebook with date and reason. Locked items are never edited silently.

---

# Part I: Research Protocol

## 1. Summary

Thousands of dead satellites, spent rocket stages, and fragments orbit Earth with no way to steer. Atmospheric drag slowly pulls them down until they reenter. Drag depends on the air density at orbital altitude, and that density swells and shrinks with solar and geomagnetic activity (space weather). Predicting reentry is therefore a physics problem: model the drag, model the density, estimate how strongly drag acts on the object, and integrate the decay. A forecast is only as good as the weakest of those physical inputs.

**Working claim:** I built a physics-based orbit-decay model for uncontrolled objects in low Earth orbit and used held-out data to measure which physical uncertainty most limits reentry prediction at horizons of 30 days or less. I then measured whether adding space-weather information improves forecast accuracy and the calibration of prediction intervals, resolved by space-weather regime.

**Research questions**
1. **Error budget (supporting):** which physical input (atmospheric density model, space-weather forcing, or ballistic coefficient estimation) contributes most to reentry forecast error?
2. **Density model by regime (primary):** do differences between density models become meaningful under particular space-weather regimes, even if the overall effect is negligible?
3. **Space-weather value (secondary, overlaps Leonid):** does adding space-weather inputs improve short-horizon (30 days or less) forecasts over a physics baseline?
4. **Interval honesty:** are the stated prediction intervals calibrated, overall and by space-weather regime?

Data analysis is the instrument, not the subject. Frozen data, chronological held-out testing, and calibrated intervals are used to measure the physics honestly.

The claim is modest on purpose. A dominant error source, no dominant error source, improvement, no measurable improvement, and improvement only under some conditions are all valid, reportable results.

## 2. Why this matters

Reentry timing affects collision-risk planning, ground-risk warnings, and estimates of how much material burns up in the atmosphere. A forecast is only useful if its uncertainty is honest. A "90% interval" that contains the true reentry date only 60% of the time is worse than none, because people act on it. Knowing which physical input limits the forecast tells operators where better models or better space-weather prediction would pay off.

Environmental and policy motivation (orbital debris as a shared-resource problem, atmospheric effects of reentry) is context. It is not a result this project claims.

## 3. Key terms

- **TLE (two-line element set):** a public record of an object's estimated orbit, updated as it is tracked. It has an orbit epoch and a separate publication (creation) time.
- **Space-weather indices:** F10.7 (solar radio flux) and Kp/Ap (geomagnetic activity). They drive atmospheric density.
- **Atmospheric density model:** an empirical model (NRLMSIS family) that returns air density from altitude, position, time, and space-weather indices.
- **Ballistic coefficient (B):** mass divided by drag coefficient times cross-sectional area. A larger B means drag acts less on the object.
- **Issue time:** the moment a forecast is made. Only information available at or before it may be used.
- **Oracle (diagnostic) input:** an input that uses information from after the issue time. Used only to measure error sources, never reported as a forecast.
- **Coverage:** the fraction of true outcomes inside the stated interval. Three kinds are kept separate: guaranteed (under stated assumptions), observed (on the data), and expected future.
- **Conformal prediction:** a method that builds prediction intervals from past forecast errors.
- **Effective sample size:** the sample size after accounting for correlated errors. It is smaller than the raw count.

## 4. Scope

- **In scope:** uncontrolled objects (rocket bodies, debris, dead payloads) that decayed from 2015 to 2025, well-tracked objects only (with sufficient terminal tracking), forecast at horizons of 30 days or less before reentry.
- **Out of scope:** controlled deorbits, active constellation satellites, maneuvering objects, objects still in orbit, ground-impact prediction, and emissions estimation.
- **Scope limit stated wherever results appear:** only objects that actually decayed are scored.

## 5. The physics of the forecast

### 5.1 Governing relations

- **Drag acceleration:** a_drag = -(1/2)(1/B) rho v_rel^2 (unit vector along relative velocity), where B = m / (Cd A), rho is air density, and v_rel is velocity relative to the rotating atmosphere.
- **Decay rate, near-circular orbit:** da/dt = -(rho / B) sqrt(mu a) (1 - r w_E cos i / v)^2, where a is semi-major axis, mu is Earth's gravitational parameter, w_E is Earth's rotation rate, i is inclination, and the bracketed factor accounts for the atmosphere co-rotating with Earth.
- **Eccentric orbits:** drag is averaged numerically around the orbit. The method and its eccentricity cutoff are recorded in Step 4.
- **Density:** rho = rho(altitude, position, time, F10.7, 81-day mean F10.7 (trailing, ending the last complete day before issue), Ap) from an NRLMSIS-family model, version recorded.
- **Forecast:** integrate the decay forward until the object reaches the decay altitude defined in Step 4. The time to reach it is the forecast remaining life.

### 5.2 Where physical uncertainty enters

| Input | Why it is uncertain | How this project handles it |
|---|---|---|
| Atmospheric density model | Empirical model with errors that can grow in disturbed conditions | Two density models compared (Test Plan D) |
| Space-weather forcing | Future F10.7 and Ap are not known at issue time | Four arms: none (1), realistic (2), persistence backup (2b), observed (3) (Step 3) |
| Ballistic coefficient | Shape, attitude, tumbling, and drag coefficient are not directly observed and can change during decay | Rolling-window estimate before issue, compared against a hindsight value (Test Plan D) |
| Orbit and eccentricity treatment | Simplified averaging can bias decay rate | Sensitivity test (Step 15) |
| Tracking data | TLEs are fitted estimates with their own noise | Label-noise gate and point-in-time rules (Step 0B) |

**Known degeneracy, stated up front:** the ballistic coefficient is fitted from observed decay using a density model, so density error is absorbed into the fitted value. Density error and ballistic coefficient error cannot be fully separated (Briden 2022; Gondelach 2017; Leonid). Refitting BC after a density swap absorbs the density difference and can make density models look equivalent by construction (see Test Plan D). The error-budget results are reported with this limit stated.

## 6. Prior work and lessons applied

### 6.1 Closest prior work

- **Leonid Space (Shambaugh, arXiv 2601.02453):** 934 deorbited objects, three scenarios that remove hindsight in stages (perfect knowledge, known weather with estimated drag, forecast weather), with probabilistic forecasts scored by CRPS and a calibration score. As I read it, it tests a single 1-year horizon, ends the forecast at a 300 km semi-major axis rather than at decay time, tunes dispersion on the same test set, reports no breakdown by space-weather regime, and keeps its ballistic-coefficient method proprietary.
- **Pardini and Anselmo (2018), IADC reentry test campaigns:** about a +/-20% window was needed for 90% confidence and about +/-30% for 95%. Targets were mostly targets of opportunity. Read as abstract, highlights, and introduction only; full text unread.
- **Space-Track operational predictions (TIP messages):** the operational reference. They begin only a few days before decay.
- **Conformal prediction in the space domain:** adaptive conformal inference guarantees long-run coverage under distribution shift, as I read it marginally and not conditional on regime. I found no work applying conformal prediction to reentry timing. The search was limited, so this is not proof of absence.
- **ESA and related density-model studies (Stevenson 2018; Bastida Virgili 2021; Briden 2022):** compared density models by reentry timing and found no consistently superior model near reentry. Briden used 3 objects. I found no regime-resolved comparison. Gondelach (2017) is cited via other papers, not yet read (marked per the rule below as unread until read in full).

Works I have only seen cited in another paper's bibliography are not cited here until I have read them.

### 6.2 What this project does differently

- Horizons of 30 days or less, forecasting to the actual decay time.
- Interval coverage resolved by space-weather regime.
- Density-model comparison by space-weather regime (primary); three-input error budget is supporting only, because BC-density confounding is documented (Briden 2022; Leonid; Gondelach 2017) and two contrasts overlap Leonid.
- Comparison against a fixed +/-20% rule and internal baselines (Model A, centered Model A). Space-Track operational comparators dropped per PREREG Amendments 16/20 and 34 for lack of verified point-in-time overlap at 30 d and 14 d horizons.
- An open, point-in-time, reproducible evaluation. This is a supporting contribution only.
- "Space-weather forecast skill is the bottleneck" is not a headline unless this project's own data support it.

### 6.3 Amendments adopted before Step 1 (notebook, 10/30/2026)

1. Working claim narrowed as in 6.2.
2. A fixed +/-20% interval rule added as a baseline alongside Models A, B, and C.
3. Step 0C tests whether space-weather arms 1 and 2 are distinguishable by horizon, because NOAA's outlook beyond about a week relies mainly on 27-day persistence.
4. Step 0B counts Kp of 6 or more events by year and checks whether regime is confounded with solar-cycle phase.
5. Leonid Space is cited as the closest prior work.

### 6.4 A lesson from an earlier project

An earlier project of mine, on Falcon 9 landing reliability versus booster reuse, was stopped at its validation stage. Only 6 landing failures exist in 616 attempts, so the data could not answer the question, even though a feasibility check had passed on raw row counts. The lesson shaped this protocol: Step 0 tests whether the data can answer the question (event counts, effective sample size, statistical power) before any modeling begins.

### 6.5 Amendments adopted 11/03/2026 (post hoc, after the 10/30/2026 literature review)

These amendments were written post hoc on 11/03/2026, following the 10/30/2026 literature review. They are stated plainly as adopted after the review and are not backdated:
1. Replaced RQ2 with density model comparison by regime as the primary research question. Added space-weather value as RQ3 (secondary, overlaps Leonid). Renumbered interval honesty to RQ4. Removed the phrase "how much could better space-weather prediction add" across the document.
2. Added ESA and related density-model studies (Stevenson 2018; Bastida Virgili 2021; Briden 2022) to prior work (Section 6.1), noting Briden used 3 objects and no regime-resolved comparison was found; added Gondelach 2017 as cited via other papers, not yet read.
3. Updated Section 6.2 to make density-model comparison by regime primary; error budget is supporting only due to BC-density confounding (Briden 2022; Leonid; Gondelach 2017) and Leonid overlap, removing novelty claims for the error budget.
4. Updated Section 5.2 to cite BC-density confounding (Briden 2022; Gondelach 2017; Leonid) and noted that refitting BC after a density swap absorbs density differences by construction.
5. Added kill rule to Step 0A and Appendix F Step 0A (drop or narrow if a published study already answers with comparable methods), along with open verification items (Space-Track terms, historical decay messages, TIP window definitions, Leonid 0.1% spread).
6. Tiered Test Plan D contrasts into primary (density model swap by regime with BC refit vs BC frozen variants) and secondary (replication of Leonid at horizons of 30 days or less: space-weather forcing and hindsight BC), with pre-registered interaction as density by disturbed regime.
7. Relabeled Test Plan B as secondary replication of Leonid's staged-hindsight design at short horizons, removing framing of the arm 2 vs arm 3 gap as the main estimate.
8. Added Step 0C power and minimum detectable difference computation for density-by-regime contrast (variants a and b) using disturbed storm sample size. Added decision rule: if power is under 80% for the smallest meaningful difference (pre-stated at 5% in median absolute log error based on operator uncertainty scale), RQ2 is reported as descriptive only in the headline. Preserved locked 15% rule.
9. Added two pre-written headlines in Step 16 for density model differences by regime and null results.
10. Added pre-registration fields in Appendix C for primary contrast, BC-refit vs BC-frozen variants, smallest meaningful density difference, and kill rule text.
11. Updated Appendix F Step 0A requirements (full citation, date read, read-in-full vs bibliography-only, amendment list including +/-20% baseline) and Step 14 requirements (both variants a and b reported).
12. Bumped protocol header version from v3 to v4.

### 6.6 Amendments adopted 11/14/2026 to 11/19/2026

Note: Numbered in a single unified sequence (25 to 35) aligned with PREREG.md and notebook entries.

25. (11/12/2026) Retained TLE records that lack checksums (short records, mostly 2015 to 2020). Reason: excluding them would remove most historical tracking data from 2015 to 2020. Overlap checks showed 99.01% to 99.74% agreement; checksum-valid records are kept on conflict. Could affect tracking counts and label timing.
26. (11/12/2026) Excluded 510 objects decaying in 2026 from in-scope candidates (5,601 retained, 2015 to 2025). Reason: yearly bundle tle2026 is unpublished and incomplete; candidates decaying in 2026 lack full-year tracking history. Could affect test block size and candidate counts.
27. (11/12/2026) Duplicate-removal rule restricted to objects with eccentricity at or below 0.01. Reason: original near-circular noise threshold was invalid for eccentric orbits. Removed 111 additional rows without changing scored object counts. Could affect TLE counts for eccentric objects only.
28. (11/16/2026) Clarified Sections 8 and 9.0B that the same flat minimum of 3 tracking records created in the 14 days before issue applies in every altitude band; report retention by band. Resolves wording conflict without changing numeric minimum.
29. (11/16/2026) Kept primary 0C estimates training-only and permitted validation data only for a separately labeled ICC sensitivity, with no calibration or tuning.
30. (11/16/2026) Signature B dropped after failing its debris false-positive criterion (18.2% vs 5% threshold); scored population uses Signature A only. Date `00b_stepB.py apply` was first run: 11/07/2026.
31. (11/19/2026) Defined governing label-noise statistic, formula, and per-horizon tolerance: gap-dependent uncertainty statistic, noise = max(12.0 h, 0.20 * gap_h). Formula: noise = max(12.0, 0.2 * gap_h). Tolerance is 72.0 h at 30 d, 33.6 h at 14 d, 16.8 h at 7 d (10% of horizon). Reason: reconcile definition in text with calculation in code and results. Could affect horizon selection gate and retained horizon set.
32. (11/19/2026) Final-test statistical inference rule for primary paired model comparison. Resolves D3. Sidedness: one-sided. Significance level: alpha = 0.05. Resampling unit: paired dual bootstrap by decay week and parent cluster. Test statistic: relative reduction in median absolute log error, 1 - (median |log(e_cand)| / median |log(e_base)|). Reason: reconcile Section 8 binding rule 6 with 0C practice before Step 6. Could affect statistical significance determinations on final test. (sidedness superseded by Amendment 36)
33. (11/19/2026) Step 0C item 10 (density-by-regime power evaluation, variants a and b) deferred to post-Step 4 under D1/D2. If power at the 5% smallest meaningful difference in median absolute log error is under 80% using the disturbed storm sample size, the RQ2 headline is reported as descriptive only. Reason: requires physics Models B and C across density models and BC variants. Could affect RQ2 headline status.
34. (11/19/2026) Space-Track comparator 60day_msg dropped for lack of verified point-in-time overlap at retained horizons (30 d and 14 d). Reason: TIP comparator was dropped for lack of overlap, and 60day_msg overlap remains unverified. Evaluation relies on internal baselines: Model A, centered Model A, and fixed +/-20% interval rule. Could affect Test Plan B and secondary comparator reporting.
35. (11/19/2026) Repository handling of raw data under data/frozen: untrack and gitignore data/frozen raw TLE files, keeping them local and relying on CHECKSUMS.txt for verification. Reason: Space-Track redistribution terms remain unverified; raw TLE-derived data should not be tracked remotely without verified permission. Could affect repository structure and open data dissemination.
36. (12/03/2026) Primary paired test changed from one-sided alpha 0.05 to two-sided 95%. Statistic unchanged: relative reduction in median absolute log error, 1 - (median |log(e_cand)| / median |log(e_base)|). Resampling unchanged: paired dual bootstrap by decay week and parent cluster. A result is 'detected' only if BOTH bootstrap 95% percentile intervals (2.5th and 97.5th percentiles) exclude 0, and in the same direction. Direction positive = improvement, negative = harm; both are reportable findings. Supersedes Amendment 32 on sidedness only. Reason: no pre-assumed direction for RQ2 and RQ4; harm must be detectable. Could affect: 0C power (previously computed one-sided), final-test significance calls, all Test Plan contrasts.
37. (12/03/2026) Real-data tests use at least 9,999 bootstrap resamples (paired dual bootstrap by decay week and parent cluster): the Step 10 final test and all Test Plan A to D contrasts. Reason: the 0C re-check used 199 resamples, which leaves about 5 draws in each 2.5% tail, so interval edges are noisy. 0C results are unchanged and retained with the 199-resample flag. Could affect final-test significance calls and Test Plan interval widths.
38. (12/13/2026) Historical NOAA 27-day outlooks are recoverable (weekly PDF reports 2014 to 2025, 626 reports). Arm 2 is the latest NOAA outlook usable at issue time (usable from 00:00 UTC the day after the report date). Persistence of recent observed F10.7 and Ap is the backup arm. This replaces "persistence ... or NOAA's 27-day outlook if recoverable". Reason: historical weekly NOAA outlook PDFs were recovered and verified, resolving the Step 0B open item and fixing a causal arm 2 definition before modeling. Could affect: Step 3 arm 2 forecasts, Test Plan B, and Test Plan D space-weather forcing contrasts.
39. (12/13/2026) Days past the end of an outlook use the 27-day repeat: the value from the same report 27 days earlier. About 8 of 31 days on average at 30 d, up to 18, and at most 2 at 14 d. Reason: weekly NOAA reports cover 27 days from the report date, so a 30-day forecast window (and up to 2 days at 14 d depending on report age) extends past the end of the report and needs a fixed fill rule. Could affect: arm 2 forecasts at 30 d (and to a smaller extent 14 d), Test Plan B, and Test Plan D space-weather forcing contrasts.
40. (12/13/2026) F10.7 81-day mean is trailing, never centered, with at least 78 of 81 observed days. A blank F10.7 day (GFZ -1.0, 9 days in 2015 to 2025) reuses the last observed value and is flagged. Reason: a centered 81-day mean uses future F10.7 after issue time and violates point-in-time integrity, and GFZ uses -1.0 for missing daily F10.7 values. Could affect: NRLMSIS density inputs across Models B and C, and forecasts on or near the 9 flagged days.
41. (12/17/2026) Step 3 rules E1-E5 and arm definitions recorded after Step 0. D9 applies; not a pre-data lock.
42. (12/17/2026) Arm 1 constants = pre-2015 GFZ means; GFZ day D usable from D+1 00:00 UTC; Arm 2b = last observed values held.
43. (12/17/2026) Test Plan C alternatives C1 (CubeSat fleets in) and C2 (>=5 TLEs in 14 d, max gap <=72 h), plus "conclusion changed" rule (detection status flips or primary estimate moves >5 points of median abs log error).
44. (12/17/2026) E3 scored-set rule: the scored population is every object passing the 3-record, 14-day rule; models unable to forecast a row record "no forecast" rather than dropping it. Reason: the baseline's fit window must not decide who gets scored. Affects paired test sets, not the 3,332/3,468 populations.

## 7. Design criteria and constraints

Written before any modeling.

**Criteria**
1. **Point accuracy:** median and 90th-percentile absolute error of predicted remaining time to reentry, at each horizon.
2. **Interval calibration:** observed coverage versus nominal (50% and 90%), with confidence intervals, overall and by space-weather regime.
3. **Interval sharpness:** mean interval width in days, and the interval score, which penalizes both intervals that are too wide and intervals that miss.
4. **Physical attribution:** primary: the change in median absolute log error from a density-model swap, resolved by space-weather regime (with both BC-refit and BC-frozen variants); secondary: the reductions in median absolute log error from correcting space-weather forcing and ballistic coefficient, all with confidence intervals.

**Constraints:** public data only, no hardware, compliance with data-provider terms, computation on a laptop.

## 8. Fixed definitions and rules

**Forecast task**
- **Target:** remaining time to reentry in days, from issue time to the official decay time, defined as the SATCAT decay date at 12:00 UTC, plus or minus 12 hours.
- **Horizons:** 30 and 14 days before reentry (the 7, 3, and 1 day horizons were dropped after failing the Step 0B label-noise gate).
- **Requirement:** at least 3 tracking records created in the 14 days before issue, using the same flat minimum in every altitude band. Report retention by band.
- **Output:** a median forecast with 50% and 90% intervals.
- **Error scale:** natural log of predicted over actual remaining time (errors grow with horizon), reported alongside absolute days.
- **Reporting:** by actual lead time and by predicted-remaining-life bin, since a real user knows only the prediction. Interval calibration groups use the predicted bin.

**Space-weather regimes (fixed now)**
- Disturbed: at least one 3-hour Kp of 6 or more in the forecast window.
- Moderate: maximum Kp of 5 to under 6.
- Quiet: maximum Kp under 5.
- Regime is recorded both for the 3 days before issue and for the window to decay. Regime labels are stratum labels from observed Kp, never model inputs. Also report by 3-day pre-issue regime.
- **Storm event:** a block of 3-hour Kp values of 6 or more, merged when separated by less than 48 hours. Counts are also reported with 12-hour and 24-hour merge windows as a sensitivity check.

**Binding rules**
1. **Point-in-time integrity:** every forecast uses only tracking records meeting the publication-lag rule (TLEs count as available from epoch + 24 h, which must be at or before issue time), and only space-weather values available at issue time for its arm (NOAA reports count as available only from 00:00 UTC the day after their report date). The scored population is every object passing the 3-record, 14-day rule. A model that cannot forecast an object (e.g. Model A with fewer than 3 usable points in its 10-day window) is recorded as 'no forecast' for that row, with the count reported. Primary paired tests use objects where both models in the pair produced a forecast. The full-population result is reported as a secondary.
2. **Three-way chronological split:** training, validation, final test. No random split as a primary analysis.
3. **The final test block is opened once.** Any model change afterward is a new development cycle and needs a new untouched period.
4. **No tuning on the final test.**
5. **Pre-commitment:** thresholds, regimes, exclusion rules, metrics, and split are written, dated, and version-tagged before any result that could influence them exists.
6. **Cluster-aware statistics:** confidence intervals and hypothesis tests use a paired dual block bootstrap by decay week and parent cluster, with two-sided 95% (Amendment 36), and test statistic defined as relative reduction in median absolute log error (Amendment 32, resolving D3). Objects decaying in the same storm are not treated as independent.
7. **Paired comparisons** on identical objects and issue times.
8. **All pre-specified metrics are reported,** including unfavorable ones, with confidence intervals.
9. **Reproducibility:** frozen inputs with checksums, pinned library versions, recorded seeds, and a verified fresh-run reproduction.
10. **Every assumption traces to a sourced value** and is sensitivity-tested.
11. **Oracle inputs are diagnostics only:** perfect-foresight space weather and hindsight ballistic coefficients are labeled as such and never reported as forecast performance.

## 9. Step 0: Feasibility gate

All parts must pass before the project proceeds. Thresholds are written before results are seen. This gate tests whether the data can answer the question, not only whether data exist.

### 0A. Premise and novelty
Review published work on reentry prediction error versus horizon, atmospheric density model error, drag-based decay prediction, uncertainty quantification for reentry, and conformal prediction for time series, including Space-Track's own decay predictions as the operational reference. The review is recorded in the notebook (entry dated 10/30/2026). Its outcome is Section 6: the kill rule was partly triggered and the claim was narrowed to the part not already answered.

Combining reentry forecasting with conformal prediction is not by itself treated as a gap.

Kill rule (adopted 11/03/2026, after the 10/30 review): If a published study already answers a research question using comparable methods (held-out evaluation, calibrated uncertainty, horizon of 30 days or less, forecast to actual decay time), that question is dropped or narrowed to the part the study does not cover. If no part is left that no prior study covers, the project is not pursued in its current form. On 10/30 the first condition was met for the space-weather value question (Leonid) and the density-model comparison (ESA studies, Briden 2022), so the claim was narrowed to the regime-resolved part.
Open verification items: Space-Track redistribution terms; bulk historical decay-message availability; exact TIP window definitions; Leonid's reported 0.1% density-model spread at 28 days.

### 0B. Event counts and label quality
- Pull the object catalog and decay records, tracking history (orbit epoch and creation time), and daily and 3-hourly space-weather indices. Check whether historical NOAA 27-day outlooks are recoverable. (Resolved: recoverable, see Amendment 38.)
- **Uncontrolled filter,** fixed in advance:
  - Exclude large constellation fleets (Starlink, OneWeb, Iridium, and similar) and active payloads.
  - CubeSat fleets (for example Flock and Lemur) are excluded in the main rule and included in an alternative rule for Test Plan C.
  - Exclude objects with a maneuver signature that drag cannot produce: a sustained rise in semi-major axis, or a change in perigee with apogee roughly constant.
  - Exclude decays reported as controlled.
  - Count every exclusion.
- **Tracking-history requirement:** apply the same flat minimum of 3 records created in the 14 days before issue in every altitude band. Three altitude bands are measured at each horizon's issue time; report retention by band, which objects the requirement removes, and the resulting scope.
- Report counts by year, object class, altitude band, size, and regime, plus tracking coverage and the number of **distinct storm events** (Section 8). Count Kp of 6 or more events by year from GFZ data and check whether regime is confounded with solar-cycle phase.
- **Label-noise gate:** compare official decay times with the last tracking record. The resolution of a horizon is defined as 20% of that horizon. Tolerance is half of horizon resolution (10% of horizon: 72.0 h at 30 d, 33.6 h at 14 d, 16.8 h at 7 d). Label-noise statistic is defined per Amendment 31 as the gap-dependent uncertainty statistic, noise = max(12.0, 0.2 * gap_h), where gap_h is the elapsed time from the last tracking record to the official decay label. Drop any horizon where label noise exceeds tolerance for more than 25% of objects.
- **Provisional thresholds** (justified or revised by 0C, with revisions logged):
  - at least 300 usable decays in total
  - after the three-way split, at least 100 in the final test block
  - at least 40 disturbed decays overall, and at least 15 in the final test block spanning at least 3 independent storms
- **If disturbed thresholds fail,** the storm analysis is reported as descriptive only. **If total counts fail,** narrow to one object class or horizon range, or switch projects.

### 0C. Power by simulation
Use training-period data for all primary estimates. A separately labeled ICC sensitivity may use validation-period data under Amendment 29; do not use validation data to calibrate variance or tune a model. Do not use final-test data.
1. Run a crude empirical baseline and compute its errors.
2. Estimate error variance per horizon and the correlation among objects decaying in the same week. Compute the effective sample size.
3. Simulate paired baseline and candidate errors where the candidate is 10%, 15%, and 25% better, preserving the estimated correlation (also at zero and double the estimate).
4. Run the planned paired test on each simulated dataset.
5. Power is the fraction of simulations in which both bootstrap 95% two-sided intervals exclude 0 on the improvement side (Amendment 36).
6. Compute how precisely coverage can be measured in the disturbed regime, and whether 80% can be distinguished from 90%.
7. Test whether arms 1 and 2 are distinguishable at each horizon. If they are not, arm 2 is reported as equivalent to arm 1 at those horizons.
8. Compute the detectable size of each error-budget contrast in Test Plan D.
9. Justify, with sources, why a 15% improvement would matter for reentry forecasting.
10. Compute power and minimum detectable difference for the density-by-regime contrast, in both variants (a) and (b), using the disturbed-regime effective sample size (storms, not objects). Deferred to after Step 4 under D1/D2 and Amendment 33 because it requires Models B and C across density models and BC variants.
11. Pre-stated smallest meaningful density-model difference: 5% in median absolute log error at any horizon (paired, same objects and issue times), within a regime. Basis: Pardini and Anselmo (2018) needed about a +/-20% window for 90% confidence, so a density-model swap that shifts median error by 5% moves the forecast by a quarter of that operational uncertainty window. A smaller shift is inside the noise operators already budget for. The 5% threshold is my judgment, set before any results exist, and is not taken from a source.

Real held-out errors are never edited to manufacture power.

**Decision rule, fixed in advance:** if power is under 80% for a 15% improvement, first test whether a narrower question (one object class, or short horizons only) is detectable and worthwhile. If none is, the project is not pursued in its current form. If power for the primary density-by-regime contrast is under 80% for the pre-stated smallest meaningful density-model difference (5% in median absolute log error), RQ2 is reported as descriptive only and this is stated in the headline.

### 0D. Walking skeleton
Run the entire pipeline on about 25 objects: data pull, decay label, space-weather join, forecasts, intervals, coverage scoring. The 0D walking skeleton ran Model A with a fixed +/-20% interval and no space-weather join (D7); Check 5 evaluates Model A's altitude fit and reruns with Model B after Step 4. All checks must pass:
1. Every forecast uses only records with availability (TLE epoch plus 24 hours) at or before its issue time.
2. Deleting outputs and rerunning from frozen inputs reproduces them.
3. Manual inspection of 10 objects finds no controlled objects.
4. Date and time-zone handling is verified.
5. Modeled decay for a few objects is compared against their observed altitude history as a physics sanity check.
6. Runtime is recorded to estimate full-scale cost.

### 0E. Go/no-go record
A dated verdict per part, written before Step 1: threshold, measured value, pass or fail, any narrowing of the claim, and whether the fallback is triggered.

**Fallback:** a launch-cadence simulator for Falcon 9, with its own Step 0 under the same rules. Its limitation is that model-based bottleneck findings cannot be validated as true causes.

## 10. Procedure

### Step 1: Lock the goal, forecast task, and criteria
Record Sections 7 and 8 as final, dated, before any model code.

### Step 2: Pull and freeze the dataset
Sources: Space-Track, GFZ Potsdam, and historical NOAA 27-day outlooks. Log each source, query, date, and row count as pulled. Freeze with a snapshot date and checksums. Raw files are never edited. Build a point-in-time table of exactly which records and space-weather values were available for each forecast.

### Step 3: Exclusion rules and space-weather arms
Exclusion rules (recorded post-Step-0; D9 applies):
- **E1 (Controlled deorbits):** NOT APPLIED. No controlled-decay field exists in the pulled data. The planned filter depended on gp_history, which was cancelled 11/9/2026. Only screens: Signature A (E4, near-circular only) and a manual check of 10 objects (Step 0D Check 3, none found). Limitation: controlled decays may be in the scored set. Any later screen is a sensitivity run only.
- **E2 (Ambiguous decay dates):** exclude objects with Space-Track/TIP label mismatch (`mismatch == True`). Reason: ground-truth decay time is uncertain. Stated limit: single-source labels are retained and flagged (`single == True`).
- **E3 (Tracking gaps):** require at least 3 TLEs in the 14 days before issue (available by `epoch + 24 h <= T0`). Reason: minimum data to fit ballistic coefficient and initial state. The scored population is every object passing the 3-record, 14-day rule. A model that cannot forecast an object (e.g. Model A with fewer than 3 usable points in its 10-day window) is recorded as 'no forecast' for that row, with the count reported. Primary paired tests use objects where both models in the pair produced a forecast. The full-population result is reported as a secondary.
- **E4 (Maneuvering payloads):** exclude Signature A (SMA rise > 5 * 0.2158 km on 3+ consecutive sets) for near-circular objects (`e_med <= 0.01`). Reason: orbit-raising maneuvers break passive decay assumptions; Signature B was dropped (Amendment 30). Stated limit: unchecked for eccentric objects (`e_med > 0.01`).
- **E5 (Fleet membership & cluster cap):** exclude `PAYLOAD` objects matching constellations (`STARLINK|ONEWEB|IRIDIUM|GLOBALSTAR|ORBCOMM|KUIPER|GUOWANG|QIANFAN`) or CubeSat fleets (`FLOCK|LEMUR|DOVE|SPACEBEE`), and cap each parent cluster at 30 objects (exempting `1998-067` ISS deployments). Reason: active station-keeping and cluster dominance. Stated limit: name filter is `PAYLOAD`-only; breakup debris named after a fleet is kept.

Test Plan C alternatives (chosen post-counts, not sourced):
- **C1:** include CubeSat fleets (`FLOCK|LEMUR|DOVE|SPACEBEE` payloads) while retaining all other rules.
- **C2:** stricter tracking-gap tolerance requiring >=5 TLEs in 14 d and max gap <=72 h.
- **"Conclusion changed" rule:** a sensitivity changes the conclusion if detection status flips or the primary estimate moves by >5 percentage points of median absolute log error.

Four arms, on the same objects and issue times:
1. **No input:** fixed climatological means (pre-2015 GFZ). Its bias flips sign: too dense in train, too thin in validation and test. Sensitivity: training-block means.
2. **Realistic input (primary):** latest NOAA 27-day outlook usable at 00:00 UTC the day after report date; days past outlook end take the value from the same report 27 days earlier (Amendments 38-40). Trailing 81-day F10.7 mean, min 78 days, carry-forward flagged.
2b. **Persistence (backup):** last fully observed daily F10.7 and Ap held. Sensitivity: 27-day mean Ap.
3. **Observed input,** "perfect foresight." Oracle input and upper bound, not a forecast. Stored in a separate ORACLE file; a check script asserts arms 1, 2, 2b never import it.

### Step 4: Define the models
Each model is written as an equation and parameter table so another person can rebuild it.
- **Model A (empirical):** extrapolates the recent decay rate of orbital altitude from the 10 days before issue. Shows what the physics adds.
- **Model B (physics, no space-weather forcing):** integrates orbit decay under drag using the relations in Section 5.1, with an NRLMSIS-family density model (version recorded) driven by fixed inputs. Specify the orbit-averaging method, eccentricity handling, drag coefficient assumption and its sourced range, decay altitude, and how that altitude maps to the official decay time.
- **Model C (physics with space weather):** identical to B, changing only the F10.7 and Ap inputs according to the arm. B versus C isolates the effect of space weather.
- **Ballistic coefficient:** estimated in a rolling window before issue by fitting the observed decay rate. Window length, minimum record count, and handling of poorly constrained fits are specified. Tumbling can change drag over time, so poor fits are flagged and reported, not hidden.
- **Reference methods:** a fixed +/-20% interval around each model's median forecast (the benchmark conformal intervals must beat on interval score), and Space-Track predictions at horizons where they exist.

### Step 5: Interval method and data split
- **Interval method:** adaptive (rolling) conformal prediction on log-ratio errors. Standard split conformal was considered and rejected because it assumes exchangeable errors, and these errors are correlated within storms and drift with solar activity. The procedure and its assumptions are recorded.
- **Split:** training (develop), validation (compare, diagnose, redesign), final test (locked, with a disturbed period never examined in development, chosen by date and not by model performance). Dates are recorded before fitting.

### Step 6: Fit on training data only
Record the full specification: dataset snapshot and checksum, exclusion rules, split dates, variables, density model version, ballistic-coefficient window, conformal settings, library versions, seeds, and first-pass results as-is.

**Checkpoint:** compare real error variance and correlation with the Step 0C assumptions. If they differ substantially, rerun 0C before continuing.

### Step 7: Validate on the validation block (Test Plan A, Run 1)
All models, arms, and horizons: error, coverage, width, interval score, regime breakdown. Record the gap in full before cleaning anything up. Examine the 10 worst forecasts individually (tumbling, label noise, density error, tracking gaps) and label the likely physical cause of each. *Notebook: Model V1, failure, diagnosis.*

### Step 8: Redesign from the specific failure
Changes are chosen from what Step 7 showed, not decided in advance: ballistic-coefficient window, object-class split, outlier handling, density input, orbit-averaging method, interval method, or a physically justified added variable. Each change is recorded with the finding that motivated it. Refit and re-validate on validation data only, repeating until performance is defensible or a named limitation is reached.

### Step 9: Lock the final model
Freeze features, parameters, interval method, exclusion rules, horizons, and metrics in writing, dated and version-tagged.

### Step 10: Final evaluation
Run the locked model once on the final test block. Report every pre-specified metric with block-bootstrap confidence intervals, including disappointing results.

### Steps 11 to 14: Test Plans A, B, C, D
Run the four test plans in Section 11, three runs each.

### Step 15: Sensitivity analysis
1. **One factor at a time:** exclusion rule, ballistic-coefficient window, drag coefficient assumption, orbit-averaging method, interval method, disturbed-regime threshold, storm merge window.
2. **Selected interactions** chosen in advance, such as density model by disturbed regime.
3. Name the single assumption to which the conclusion is most sensitive.
4. If the data allow, a secondary test that trains on quiet periods and tests on disturbed ones. It is labeled a test of distribution shift, not of the main question.

### Step 16: Report the result
The headline is whichever statement the evidence supports. Pre-written options:
- Correcting [density model / space-weather forcing / ballistic coefficient] removed the most error: median error at horizon H fell by X% (confidence interval Z).
- No single physical input dominated; errors were spread across inputs.
- Space-weather input reduced median error at horizon H by X%, with coverage of Y% (confidence interval Z).
- Median accuracy improved, but intervals were not better calibrated.
- Coverage improved only by widening intervals; the interval score was unchanged.
- Intervals were calibrated in quiet conditions, while disturbed-regime coverage is reported as descriptive only.
- Realistic inputs added little, while perfect foresight would help (only if the data support it).
- Density models differed only in [regime], by X% (CI Z), with BC refit [absorbing / not absorbing] the difference.
- No regime-resolved density-model difference detected; smallest detectable difference stated.
- No measurable improvement at this sample size, with the smallest detectable effect stated.

The project is named only after this step.

### Step 17: Application layer
Orbital Watch, my existing web application on orbital debris, displays forecasts and uncertainty bands for a selected object with the three arms side by side. This demonstrates the result. It is not part of the research.

### Step 18: Documents and defense
Research plan, notebook selection, and presentation follow the order: problem, physics, gap, data and exclusions, models, Step 7 failure, Step 8 redesign, locked final result, test plans, error budget, sensitivity, limitations, next steps.

## 11. Test plans (3 runs each)

**Test Plan A: Calibration (design criterion 2).** Three rolling-origin chronological folds on training and validation data, each trained on earlier data and tested on the next block. This gives replication without leaking future information. A random split is deliberately not used, because it hides temporal change.

**Test Plan B: Space-weather contribution (secondary, replication of Leonid's staged-hindsight design at short horizons; design criteria 1 to 3).** Same objects and issue times in three arms: none, realistic, observed. Paired differences in error, coverage, width, and interval score. Evaluates the gap between realistic and observed arms as a diagnostic replication, not as the project's main estimate.

**Test Plan C: Exclusion-rule sensitivity (design criterion 2).** The locked model under the original exclusion rule and the two alternatives named in Step 3. Report how coverage and the space-weather effect change.

**Test Plan D: Physical error budget (supporting; design criterion 4).** Three runs, one on each rolling-origin fold from Test Plan A (development data only; the final test block is used only for the locked model). In each run, contrasts are tiered as follows:

**Primary contrast:**
- **Density model swap, resolved by regime:** replace the primary density model with an alternative model, holding the arm fixed. Run two ways: (a) operational, BC refit after the swap; (b) BC frozen from the primary density model. Report both variants. Variant (a) null with variant (b) non-null means the fit hid the difference.

**Secondary contrasts (replication of Leonid at horizons of 30 days or less, to actual decay time):**
- **Space-weather forcing:** replace realistic input with observed input (arm 2 to arm 3). This is an oracle input and diagnostic upper bound, not an operational forecast.
- **Ballistic coefficient:** replace the rolling pre-issue estimate with a hindsight value fitted over the final tracking arc before decay. This is a diagnostic that uses future data and is never reported as a forecast.

For each contrast, report the reduction in median absolute log error by horizon and by regime, with block-bootstrap confidence intervals. Contrasts are not assumed to add up. The pre-chosen interaction is pre-registered as density by disturbed regime. Because the ballistic coefficient absorbs density error (Section 5.2), the hindsight ballistic coefficient is interpreted as the combined mismatch absorbed by the fitted value, not as a pure ballistic coefficient error.

## 12. Limitations

- Only objects that actually reentered are scored. Objects still in orbit are never evaluated.
- Official decay times carry label noise, especially for small debris.
- TLEs are fitted estimates, not direct measurements, and already absorb drag effects.
- Ballistic coefficient and density errors are partly confounded, so the error budget cannot separate them completely.
- The hindsight ballistic coefficient and the perfect-foresight arm are diagnostics and upper bounds, not operational results.
- Results apply to uncontrolled objects with long enough terminal tracking.
- Conformal coverage guarantees depend on stated assumptions that may fail in rare, extreme storms.
- The literature search was limited, so the gap statement is not proof that no similar work exists.
- GFZ F10.7, Ap, and Kp are final revised values, not what existed at issue time.
- TLE publication time is assumed as epoch + 24 h, with a 133 h sensitivity run.
- The NOAA outlook plus 27-day repeat leaves about a quarter of the 30-day window as a repeat of earlier forecast values, so 30-day arm 2 results depend on that rule.

## 13. Next steps

- Extend to controlled-reentry planning and to objects with sparse tracking.
- Combine forecast reentry times with object mass to bound atmospheric material from reentry, using sourced assumptions and sensitivity testing.
- Add attitude-dependent drag for tumbling objects.
- Evaluate the locked model on a later untouched period as data accumulate.

## 14. Where each requirement is documented

| Requirement | Location |
|---|---|
| Purpose and design criteria clearly stated | Sections 1, 2, 7 |
| Physical basis of the model | Section 5, Step 4 |
| Workable and feasible | Step 0 (0B to 0D) |
| Use of others' work considered | Section 6, Step 0A |
| Testing, redesign, retest | Steps 7, 8, 10; Test Plans A to D |
| Replication and repeated testing | Section 11 (3 runs each) |
| Interpretation supported by data | Sections 8, 11; block-bootstrap intervals |
| Next steps | Section 13 |

---

# Part II: Methodological Appendix & Research Integrity

This appendix governs research execution standards, repository organization, and research integrity.

## A. Research Integrity & AI Assistance Policy

Generative AI tools are utilized solely for literature discovery, initial syntax drafting, and sanity-checking methodology. All design decisions, mathematical modeling, code implementation, simulation execution, and scientific interpretations are independently conducted and verified by the author.

**Methodological and Research Constraints**
1. Final-test data is strictly sealed against tuning, feature selection, threshold calibration, or model choice.
2. No data, citations, sample sizes, or empirical outcomes are ever fabricated; unverified values are tagged and investigated via reproducible scripts.
3. Temporal leakage is strictly guarded against at all forecast issue times.
4. Objects decaying in the same geomagnetic storm are modeled as correlated clusters, never as independent observations.
5. Locked protocol items are immutable; any necessary procedural evolution is recorded as a numbered amendment with justification.
6. Negative and null findings are reported with equal weight to positive findings without steering toward preconceived headlines.
7. Orbital mechanics and atmospheric physics govern the forecasting methodology; data science and conformal prediction serve as empirical evaluation tools.
8. Oracle benchmarks (perfect-foresight space weather, hindsight ballistic coefficients) are restricted to diagnostic bounds and never claimed as operational forecast skill.
9. Data provider licensing and redistribution terms are verified prior to data dissemination.
10. All scripts and outputs map explicitly to their corresponding protocol step.
11. Pinned library versions, API schemas, and astronomical constants are validated against primary references.
12. Presentation style is plain, objective, direct, and concise.

## B. Repository and notebook structure

```
/PROTOCOL.md       this file
/PREREG.md         pre-committed thresholds, rules, metrics, split dates
/CHECKSUMS.txt     SHA-256 for every frozen data file
/data/raw/         gitignored (provider terms)
/data/frozen/      parquet snapshots (raw TLE-derived files untracked and gitignored per Amendment 35)
/src/              numbered scripts: pull, counts, power simulation,
                   skeleton, models A/B/C, conformal, evaluation,
                   error budget
/results/          one folder per run, with specification JSON
/notebook/         dated entries
```

Git tags: `prereg-v1` (after the Step 1, 3, and 5 rules are written) and `lock-v1` (Step 9).

Notebook entry template:
```
Date:
Step:
What I did:
What I saw (as-is):
Decision and reason:
Deviation from protocol? (Y/N, details):
```

Go/no-go record template (Step 0E):
```
Date:
Part (0A / 0B / 0C / 0D):
Threshold (written before looking):
Measured value:
Pass / Fail / Narrowed claim:
If narrowed, new claim:
Fallback triggered? (Y/N):
Data problems found:
```

## C. Pre-registration fields

Filled and tagged before the step that depends on them.

```
Kill rule text:                             [Step 0A]
Uncontrolled filter, final form (fleets, CubeSats, maneuver signature):  exclude Starlink/OneWeb/Iridium/active payloads, exclude CubeSat fleets, exclude Signature A (SMA rise > 5*sigma_a on 3+ consecutive sets for near-circular objects), exclude controlled decays; Signature B dropped (Amendment 30)
Altitude bands and history requirement per band:        [Step 0B]
Regime thresholds (Kp):                     disturbed >= 6, moderate 5 to <6, quiet <5 (locked)
Storm event definition:                     Kp >= 6 blocks merged within 48 h; 12 h and 24 h as sensitivity (locked)
Horizon resolution and label-noise rule:    resolution = 20% of horizon; drop if noise > half of it for > 25% of objects (locked)
Horizons kept after label-noise gate:       30 d, 14 d
Thresholds (total / test / disturbed):      300 / 100 / 40, with 15 in test (provisional)
Power rule:                                 >= 80% at 15% effect, else narrow or switch (locked)
Smallest meaningful density difference:     5% in median absolute log error [Step 0C]
Primary test:                               paired dual block bootstrap by decay week and parent cluster, two-sided 95%, both must exclude zero same side, >=9,999 resamples (Amendments 32, 36, 37)
Primary contrast definition (density by regime): [Test Plan D]
BC-refit vs BC-frozen variants:             [Test Plan D]
Arm 2 definition and window:                latest NOAA 27-day outlook usable at issue time (from 00:00 UTC the day after report date), with days past report end filled by 27-day repeat from same report; persistence of recent observed F10.7 and Ap is backup (Amendments 38, 39)
Exclusion rules and two alternatives:       E1 to E5, C1, C2 (PROTOCOL Step 3; PREREG Sec 10)
Density models (primary and alternative) and versions:      [Step 4]
Drag coefficient assumption and sourced range:              [Step 4]
Orbit-averaging method and eccentricity cutoff:             [Step 4]
Decay altitude and mapping to decay time:   [Step 4]
Ballistic coefficient window / min records / poor-fit rule: [Step 4]
Hindsight ballistic coefficient definition (diagnostic only): [Step 4]
Fixed +/-20% rule definition:               [Step 4]
Conformal procedure and assumptions:        [Step 5]
Split dates (train / validation / test):    train = 2015-01-01 to 2022-12-31; validation = 2023-01-31 to 2024-12-31; final test = 2025-01-31 to 2025-12-31 (with 30-day embargo at each boundary)
Final model specification:                  [Step 9, tag lock-v1]
```

## D. Stop conditions

Halt and log if any occurs:
- Final test data used before Step 9 is complete.
- A forecast found using a record published after its issue time.
- Controlled or maneuvering objects found in the scored set.
- An oracle input found in a result reported as forecast performance.
- Event-count or power thresholds fail and no narrower worthwhile question exists.
- The Step 6 checkpoint shows error structure far from the Step 0C assumptions (rerun 0C first).
- A frozen-input rerun fails to reproduce.

## E. Project Summary & Oral Defense Framework

- Core scientific premise: "I forecast uncontrolled satellite reentry timing under space-weather uncertainty, identify which physical mechanisms limit forecast horizon, and empirically validate prediction interval honesty."
- Key presentation pivot: open with the Step 7 validation failure and the physical redesign applied in Step 8.
- Fundamental theoretical defenses: the orbital decay equation and atmospheric drag forces; space-weather coupling to thermospheric density; ballistic coefficient and atmospheric density confounding; oracle diagnostics vs. true causal forecasts; rejection of randomized cross-validation in favor of chronological blocking; storm-level clustering design effects; and simulation-based statistical power justification.
- Primary evidence selection: Step 1 pre-commitments, Step 7 diagnostic failure, Test Plan D primary contrast run, and Step 15 one-factor-at-a-time sensitivity analysis.

## F. Required notebook content by step

Every entry uses the template in Section B and is written when the work happens, dated. Failures and surprises are recorded as seen, before any cleanup. Each entry lists the minimum content. Attach or reference the script, output file, and git commit for anything computed.

**Step 0A: Premise and novelty**
- Sources reviewed: full citation, date read, and read-in-full vs bibliography-only per source, plus one-line takeaway each.
- Closest existing approaches and what each established.
- The specific gap statement.
- Kill rule (adopted 11/03/2026, after the 10/30 review): drop or narrow if a published study already answers with comparable methods; whether it triggered on 10/30, and the narrowed claim.
- Open verification items: Space-Track redistribution terms; bulk historical decay-message availability; exact TIP window definitions; Leonid's reported 0.1% density-model spread at 28 days.
- Amendments adopted, logged before Step 1, including the fixed +/-20% baseline, and post-review amendments.

**Step 0B: Event counts and label quality**
- Each data pull: source, query or endpoint, date, row count.
- Uncontrolled filter in final form, with exclusion counts per rule (fleets, CubeSats, maneuver signature, controlled).
- Count tables by year, object class, altitude band, size, regime; distinct storm events at 12, 24, and 48 hour merge windows; Kp of 6 or more by year; solar-cycle confounding check.
- Altitude-band history requirement and which objects it removed.
- Label-noise measurement per horizon, and which horizons were kept or dropped.
- Each provisional threshold against its measured value, pass or fail, and the fail action taken.
- Whether historical NOAA 27-day outlooks are recoverable, with evidence.

**Step 0C: Power by simulation**
- Baseline used, residual SD per horizon, within-week correlation, effective sample size next to the raw count.
- Simulation design: effect sizes, correlation levels, number of simulations, seed, test used.
- Power table across effect sizes and correlations.
- Coverage precision in the disturbed regime and whether 80% versus 90% is separable.
- Arm 1 versus arm 2 distinguishability by horizon.
- Detectable size of each Test Plan D contrast.
- Sourced justification for why a 15% improvement matters.
- Decision-rule outcome, any narrowed question with its own power result, and any revision to the 0B thresholds with reason.

**Step 0D: Walking skeleton**
- The objects used and how they were chosen.
- Result of each check, pass or fail, with evidence (rerun diff, the 10 inspected objects, modeled versus observed altitude for a few objects).
- Every bug or data problem found and how it was fixed. Runtime and estimated full-scale cost.

**Step 0E: Go/no-go record**
- One filled template per part, dated before Step 1.
- Overall verdict, any narrowed claim, and whether the fallback was triggered.

**Step 1: Lock goal, forecast task, criteria**
- The four design criteria and the constraints, exactly as first drafted, dated.
- Target, horizons, error scale, reporting rules, scope limit, regime and storm definitions.

**Step 2: Pull and freeze**
- Each source logged as pulled: query, date, row count.
- Snapshot date, file list, SHA-256 checksums.
- Point-in-time table description and a spot-check of three objects showing what data each forecast could see.

**Step 3: Exclusion rules and arms**
- Each exclusion rule with its reasoning, dated before Step 6.
- The two alternative rules for Test Plan C and why they are plausible.
- Definition of each space-weather arm, including the persistence window for arm 2.
- Statement that arm 3 is an oracle input and an upper bound.

**Step 4: Define the models**
- Equations and parameter table for Models A, B, C, and the fixed +/-20% rule.
- Density models and versions, orbit-averaging method, eccentricity handling, drag coefficient assumption and sourced range, decay altitude and its mapping to the decay time.
- Ballistic-coefficient method: window length, minimum record count, poor-fit rule, and the hindsight definition used only for Test Plan D.
- What is held identical between B and C.

**Step 5: Interval method and split**
- Conformal procedure, its assumptions, and the rejected alternative with reason.
- Definitions of guaranteed, observed, and expected-future coverage.
- Split rule and exact dates for train, validation, final test, and how the untouched disturbed period was chosen (by date, not performance). Dated before Step 6.

**Step 6: Fit on training only**
- Full reproducibility spec (snapshot and checksum, rules, split, variables, versions, seeds).
- First-pass results as-is, including anything that looks off.
- Checkpoint comparison of real error variance and correlation against 0C assumptions, and whether 0C was rerun.

**Step 7: Validate (Test Plan A, Run 1). The most important entry.**
- Results for every model, arm, and horizon: error, coverage, width, interval score, regime breakdown.
- The calibration gap stated plainly, uncleaned.
- Diagnosis of the 10 worst forecasts, one line each with the likely physical cause.
- Hypothesis for why the model failed and what evidence supports it.

**Step 8: Redesign**
- For each iteration: the specific Step 7 finding, the change made, why it addresses the finding, and the refit and re-validation result.
- Candidate changes considered and rejected.
- Stopping condition: defensible performance or the named limitation reached.
- Confirmation that no final-test data was used.

**Step 9: Lock**
- The frozen specification, dated. Git tag `lock-v1` and commit hash.

**Step 10: Final evaluation**
- Date and time the final test block was opened, and confirmation it was opened once.
- Every pre-specified metric with block-bootstrap confidence intervals, favorable or not.
- Any deviation from the locked spec.

**Step 11: Test Plan A (calibration)**
- Fold boundaries per run. Coverage, width, error per run with confidence intervals.
- Spread across the three runs and what it implies about stability.

**Step 12: Test Plan B (space-weather contribution)**
- Results per arm per run, paired differences with confidence intervals.
- The arm 2 versus arm 3 gap and its interpretation.

**Step 13: Test Plan C (exclusion-rule sensitivity)**
- Object counts under each rule. Coverage and the B versus C gap under each rule.
- Whether the conclusion changed.

**Step 14: Test Plan D (physical error budget)**
- Primary density-model contrast: results reported for both variants (a) BC refit and (b) BC frozen, by horizon and regime, with block-bootstrap confidence intervals.
- Secondary contrasts (space-weather forcing and hindsight ballistic coefficient) by horizon and regime, with block-bootstrap confidence intervals.
- The pre-chosen interaction: density model by disturbed regime.
- Which physical input dominated, how the ballistic coefficient and density confounding limits that reading, and whether variant (a) null with variant (b) non-null shows that BC refit hid the density difference.
- Confirmation that the hindsight ballistic coefficient and arm 3 were used as diagnostics only.

**Step 15: Sensitivity analysis**
- One-factor-at-a-time table: factor, values tried, effect on the main result.
- The pre-chosen interaction tests and their results.
- The single assumption the result is most sensitive to, with evidence.
- Secondary distribution-shift test if run, labeled as such.

**Step 16: Headline**
- Which pre-written headline the evidence supports and the exact numbers.
- A statement of what was not established.
- Project name, with the date of naming (after this step only).

**Step 17: Application layer**
- What the Orbital Watch view shows, how it reads the frozen results, and confirmation it adds no new analysis.

**Step 18: Documents and defense**
- Research plan version and date.
- Notebook pages selected for submission: Step 1, the Step 7 failure, one test-plan run, and Step 15.
- Mock interview log: date, interviewer, questions that stumped me, revised answers.

**Deviations (any step).** Each deviation from this protocol gets its own entry: date, what changed, the reason, and which results it could affect.
