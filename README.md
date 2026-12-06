# Monitoring a Fraud Detection Model Over Time

Tuwaiq Club, Data Science track

**Live dashboard:** https://fraud-model-monitoring.streamlit.app/
**Backup video:** VIDEO_LINK

## The idea
A fraud model is trained once, but the data keeps changing. We trained a model on 2019 credit card transactions, then checked it month by month on 2020 to see if it still works and if the data changed.

## Data
[Credit Card Transactions Fraud Detection](https://www.kaggle.com/datasets/kartik2112/fraud-detection) (Kaggle). Simulated data: 1.85M transactions from 2019–2020, 0.52% fraud.

## Approach
- **Split by time:** train on Jan–Sep 2019, pick the model and threshold on Oct–Dec 2019, test once on 2020.
- **Features:** amount, hour, night flag, age, distance, category, and customer history built from past transactions only (hours since previous transaction, amount vs customer's average, transactions in the last 24h).
- **Models:** Logistic Regression and Random Forest. Random Forest won (validation PR-AUC 0.866 vs 0.216).
- **Threshold:** 0.819, chosen on validation to keep recall at 80% or more.

## Results on 2020
| Metric | Value |
|---|---|
| Precision | 0.795 |
| Recall | 0.780 |
| F1 | 0.787 |
| PR-AUC | 0.840 |

The model caught 3,458 of 4,431 fraud cases, with 894 false alarms out of ~923k legitimate transactions.
Its weak spot is small amounts: it catches 36% of fraud under $50, compared with about 95% above $300.

## Monitoring
The model stayed stable through 2020 (recall 73–83% every month). The only drop was in December, when holiday transactions almost doubled: customers made transactions closer together, which made some legitimate transactions look like fraud and lowered precision to 0.67.

For data drift we used PSI, comparing each month with Jan–Sep 2019. All features stayed below 0.1 (stable) except `hours_since_prev` in December (0.234, moderate), which matches the drop above.

## Repository
- `notebooks/`: run in order: 01 cleaning, 02 EDA, 03 features, 04 modeling, 05 monitoring
- `app/app.py`: Streamlit dashboard
- `models/`: saved models (needs scikit-learn 1.6.1)
- `results/`: monthly performance and drift tables used by the dashboard
- `figures/`: charts
- `data/processed/`: test predictions

## Run locally
```
pip install -r requirements.txt
streamlit run app/app.py
```

## Team
- Dhai Alkhammash
- Faisal Almejalli
- Joud Alyousef
- Lana Alhussaini
- Rayan Alzeer
- Turki Almuayli
- Abdulmohsen Alsalamah
