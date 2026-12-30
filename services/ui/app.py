import os

import requests
import streamlit as st

API = os.getenv("FRAUDSTREAM_API_URL", "http://localhost:8000")
HEADERS = {"Authorization": f"Bearer {os.getenv('API_DEMO_TOKEN', 'fraudstream-local-demo')}"}


def call(method, path, **kwargs):
    result = requests.request(method, f"{API}/v1/{path}", headers=HEADERS, timeout=5, **kwargs)
    result.raise_for_status()
    return result.json()


st.set_page_config(page_title="FraudStream", layout="wide")
st.title("FraudStream Analyst Console")

try:
    decisions, cases = st.tabs(["Decisions", "Cases"])
    with decisions:
        action = st.selectbox("Decision action", ["ALL", "ALLOW", "REVIEW", "FLAG"])
        filters = {} if action == "ALL" else {"action": action}
        items = call("GET", "decisions", params=filters)["items"]
        if items:
            st.dataframe(items, hide_index=True)
        else:
            st.info("No decisions match this filter.")

    with cases:
        statuses = ["OPEN", "IN_REVIEW", "RESOLVED", "DISMISSED"]
        status = st.selectbox("Case status", statuses)
        items = call("GET", "cases", params={"status": status})["items"]
        if items:
            st.dataframe(items, hide_index=True)
            allowed = {"OPEN": ["IN_REVIEW", "DISMISSED"], "IN_REVIEW": ["RESOLVED", "DISMISSED"]}
            if status in allowed:
                case = st.selectbox("Case to update", items, format_func=lambda row: row["case_id"])
                next_status = st.selectbox("New status", allowed[status])
                reason = st.text_input("Reason", max_chars=500)
                if st.button("Update case"):
                    call("PATCH", f"cases/{case['case_id']}", json={
                        "status": next_status, "expected_version": case["row_version"], "reason": reason or None,
                    })
                    st.rerun()
        else:
            st.info("No cases match this status.")
except requests.HTTPError as error:
    st.error(error.response.json().get("detail", "The API could not complete this request."))
except requests.RequestException:
    st.error("The FraudStream API is unavailable.")
