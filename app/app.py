import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent.parent   # repository folder

st.set_page_config(page_title="Fraud Model Monitoring", layout="wide")


@st.cache_resource
def load_model():
    return joblib.load(ROOT / "models" / "final_model.pkl")


@st.cache_data
def load_results():
    monthly = pd.read_csv(ROOT / "results" / "monthly_performance.csv", index_col="month")
    drift = pd.read_csv(ROOT / "results" / "drift_psi.csv", index_col="month")
    defaults = json.loads((ROOT / "results" / "feature_defaults.json").read_text())
    return monthly, drift, defaults


final = load_model()
model, threshold, features = final["model"], final["threshold"], final["features"]
monthly, drift, defaults = load_results()

st.title("Fraud Detection Model Monitoring")
st.caption("A Random Forest trained on 2019 credit card transactions, checked month by month on 2020.")

page = st.sidebar.radio("Page", ["Model performance", "Data drift", "Check a transaction"])

if page == "Model performance":
    st.subheader("How well does the model catch fraud in 2020?")
    c1, c2, c3 = st.columns(3)
    # overall 2020 results from notebooks/04_modeling.ipynb
    c1.metric("Fraud caught (recall)", "78.0%")
    c2.metric("Alarms that were real fraud (precision)", "79.5%")
    c3.metric("False alarms", "894 of ~923k")
    st.line_chart(monthly[["precision", "recall", "f1"]])
    low = monthly[monthly["recall"] < 0.70]
    if len(low):
        st.warning("Recall dropped below 70% in month(s): " + ", ".join(str(m) for m in low.index))
    else:
        st.success("Recall stayed above 70% in every month of 2020.")
    st.dataframe(monthly.round(3))

elif page == "Data drift":
    st.subheader("Did the data change compared with the training period?")

    def color(value):
        if value < 0.1:
            return "background-color: #1e6b34; color: white"
        if value < 0.25:
            return "background-color: #8a6100; color: white"
        return "background-color: #8b1e1e; color: white"

    st.dataframe(drift.round(3).style.map(color).format("{:.3f}"))
    st.caption("PSI per month compared with Jan-Sep 2019. Green = stable (below 0.1), "
               "orange = moderate (0.1 to 0.25), red = major change (above 0.25).")

else:
    st.subheader("Check a transaction")
    st.caption("Enter the transaction and the customer's usual behaviour. Other details use typical values from 2019.")
    categories = sorted([c.replace("cat_", "") for c in features if c.startswith("cat_")] + ["entertainment"])

    c1, c2 = st.columns(2)
    amt = c1.number_input("Amount ($)", min_value=1.0, value=100.0)
    category = c1.selectbox("Category", categories)
    hour = c1.slider("Hour of day", 0, 23, 12)
    usual = c2.number_input("Customer's usual amount ($)", min_value=1.0, value=70.0)
    hours_prev = c2.number_input("Hours since the customer's previous transaction", min_value=0.0, value=4.0)
    txn_24h = c2.number_input("Customer's transactions in the last 24 hours", min_value=0, value=3)

    if st.button("Check"):
        # start from typical values, then fill in what the user entered
        row = pd.Series(defaults, dtype=float).reindex(features)
        row[[c for c in features if c.startswith("cat_")]] = 0
        if f"cat_{category}" in row.index:
            row[f"cat_{category}"] = 1
        row["amt"] = amt
        row["hour"] = hour
        row["is_night"] = int(hour in [22, 23, 0, 1, 2, 3])
        row["amt_to_customer_avg"] = amt / usual
        row["hours_since_prev"] = hours_prev
        row["txn_last_24h"] = txn_24h

        prob = model.predict_proba(row.to_frame().T[features])[0, 1]
        if prob >= threshold:
            st.error(f"Flagged as fraud: probability {prob:.0%} (the model flags anything at {threshold:.0%} or above)")
        else:
            st.success(f"Looks legitimate: fraud probability {prob:.0%} (the model flags anything at {threshold:.0%} or above)")
