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
