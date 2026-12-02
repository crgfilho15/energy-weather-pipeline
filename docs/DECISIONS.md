# Decisions

Template (copy for each entry, newest at the bottom):

## YYYY-MM-DD: title
- Context:
- Options: A / B / C
- Chosen: (the owner's choice)
- Why:
- Trade-off accepted:

---

## 2026-12-02: Weather at prediction time (no future weather)
- Context: training on observed weather but predicting without future weather would leak information the service will not have, so the measured error would be optimistic.
- Options: A (no future weather; load lags and calendar only) / B (observed weather in training, forecast weather at serving) / C (Open-Meteo historical forecast API for both training and serving).
- Chosen: A. Features are load lags of at least the forecast horizon, plus calendar and holiday features.
- Why: B is rejected for the train/serve mismatch (subtle leakage). C is postponed: the Kaggle load dataset seems to end in 2018 and the API seems to cover only recent years (both to be verified), so there is no historical forecast for the training period.
- Trade-off accepted: the model gives up temperature, the strongest demand signal, in exchange for an honest baseline with no leakage. Revisit C if recent PJM load is ingested.

## 2026-12-02: Forecast target: day-ahead, 24 hourly values, region PJME (PJM East)
- Context: Phase 0 gate needs the forecast target fixed before Phase 1. PJME is the only region loaded in the star schema.
- Options: 1 (1 h ahead) / 2 (day-ahead, 24 h) / 3 (7 days).
- Chosen: day-ahead, 24 hourly values, region PJME.
- Why: standard format in the sector, natural seasonal-naive baseline (same hour yesterday or last week), and consistent with the decision to use no future weather. 1 h ahead is almost trivial (the 1 h lag dominates); 7 days needs a long weather forecast, which reopens the leakage problem.
- Trade-off accepted: no intra-day lags, only lags of 24 h or more.
