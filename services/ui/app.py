import os

import requests
import streamlit as st

API_URL = os.getenv("FRAUDSTREAM_API_URL", "http://localhost:8000")

st.set_page_config(page_title="FraudStream", layout="wide")
st.title("FraudStream Analyst Console")

action = st.selectbox("Decision action", ["ALL", "ALLOW", "REVIEW", "FLAG"])
params = {} if action == "ALL" else {"action": action}

try:
    response = requests.get(f"{API_URL}/v1/decisions", params=params, timeout=5)
    response.raise_for_status()
    payload = response.json()
    st.metric("Visible decisions", len(payload.get("items", [])))
    st.json(payload)
except requests.RequestException as exc:
    st.error(f"FraudStream API unavailable: {exc}")
