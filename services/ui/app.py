import base64
import html
import os
from datetime import datetime
from pathlib import Path
from uuid import UUID
from zoneinfo import ZoneInfo

import altair as alt
import pandas as pd
import requests
import streamlit as st

API = os.getenv("FRAUDSTREAM_API_URL", "http://localhost:8000")
HEADERS = {"Authorization": f"Bearer {os.getenv('API_DEMO_TOKEN', 'fraudstream-local-demo')}"}
ACTIONS = {"ALLOW": "#117f75", "REVIEW": "#bd6b25", "FLAG": "#b7465a"}
STATUSES = {"OPEN": "Open", "IN_REVIEW": "In review", "RESOLVED": "Resolved", "DISMISSED": "Dismissed"}
TRANSITIONS = {"OPEN": ("IN_REVIEW", "DISMISSED"), "IN_REVIEW": ("RESOLVED", "DISMISSED")}
SIGNALS = {
    "DEMO_HIGH_AMOUNT": "High payment amount",
    "DEMO_VELOCITY": "Several recent payments",
    "DEMO_COUNTRY_CHANGE": "Country changed",
    "DEMO_NEW_DEVICE": "Unfamiliar device",
}

ROOT = Path(__file__).resolve().parent
TIMEZONES = ("UTC", "Africa/Casablanca", "Europe/Paris", "America/New_York")
DEFAULT_PROFILE = {"display_name": "Demo analyst", "timezone": "UTC", "start_page": "Home"}


def call(method, path, **kwargs):
    response = requests.request(method, f"{API}/v1/{path}", headers=HEADERS, timeout=6, **kwargs)
    response.raise_for_status()
    return response.json()


def page_rows(resource, filters):
    key = f"{resource}-pagination"
    state = st.session_state.get(key)
    if state is None or state["filters"] != filters:
        state = {"filters": filters, "cursors": [None]}
        st.session_state[key] = state
    previous = state["cursors"]
    params = {**filters, "limit": 25}
    if previous[-1] is not None:
        params["cursor"] = previous[-1]
    return call("GET", resource, params=params), previous


def pagination(resource, page, previous):
    if len(previous) == 1 and not page["next_cursor"]:
        return
    first, number, last = st.columns([1, 2, 1])
    if first.button("Previous", disabled=len(previous) == 1, key=f"{resource}-prev"):
        previous.pop()
        st.rerun()
    number.caption(f"Page {len(previous)} · {len(page['items'])} shown")
    if last.button("Next", disabled=not page["next_cursor"], key=f"{resource}-next"):
        previous.append(page["next_cursor"])
        st.rerun()


def table(rows, **columns):
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", column_config=columns)


def time_label(value):
    zone = ZoneInfo(st.session_state.get("profile", DEFAULT_PROFILE)["timezone"])
    return datetime.fromisoformat(value).astimezone(zone).strftime("%d %b %Y · %H:%M %Z") if value else "Unavailable"


def percent(value):
    return f"{value:.0%}" if value is not None else "—"


def navigate(page, tool=None):
    st.session_state["page"] = page
    if tool is not None:
        st.session_state["active_tool"] = tool


@st.cache_data
def hero_image():
    return base64.b64encode((ROOT / "assets" / "payment-signal.webp").read_bytes()).decode("ascii")


def home():
    st.html(f"""
        <section class="fs-home" style="--fs-hero-image:url(data:image/webp;base64,{hero_image()})">
          <div class="fs-home-copy">
            <small>Payment risk workspace</small>
            <h1>Read the signals.<br>Review the risk.</h1>
            <p>Follow payment decisions, investigate alerts, and see how fraud rules behave.</p>
          </div>
        </section>
    """)
    queue, sandbox, _ = st.columns([1.15, 1.15, 2])
    queue.button("Open review queue", icon=":material/arrow_forward:", type="primary", width="stretch",
                 on_click=navigate, args=("Review queue",))
    sandbox.button("Try the rule simulator", icon=":material/science:", width="stretch",
                   on_click=navigate, args=("Tools", "Rule simulator"))
    summary = call("GET", "reports/overview")
    actions = summary["actions"]
    total = sum(actions.values())
    a, b, c, d = st.columns(4)
    a.metric("Payments evaluated", f"{total:,}")
    b.metric("Flagged payments", f"{actions['FLAG']:,}")
    c.metric("Awaiting review", f"{summary['cases']['OPEN']:,}")
    d.metric("In review", f"{summary['cases']['IN_REVIEW']:,}")
    left, right = st.columns([.95, 1.25])
    with left, st.container(border=True):
        st.subheader("Decision mix")
        if total:
            data = pd.DataFrame([{"Decision": key, "Payments": number} for key, number in actions.items()])
            donut = alt.Chart(data).mark_arc(innerRadius=61, outerRadius=92, cornerRadius=2).encode(
                theta="Payments:Q", color=alt.Color(
                    "Decision:N", scale=alt.Scale(domain=list(ACTIONS), range=list(ACTIONS.values())),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
                tooltip=["Decision:N", "Payments:Q"],
            )
            label = alt.Chart(pd.DataFrame([{"Total": f"{total:,}"}])).mark_text(
                fontSize=28, fontWeight=700, color="#24364b",
            ).encode(text="Total:N")
            st.altair_chart((donut + label).properties(height=205), width="stretch")
        else:
            st.info("Decision totals will appear after the first payment batch.")
    with right, st.container(border=True):
        st.subheader("Priority cases")
        items = call("GET", "cases", params={"status": "OPEN", "limit": 5})["items"]
        if items:
            table([{"Case": row["case_id"][:8], "Decision": row["action"], "Risk": row["risk_score"],
                    "Updated": time_label(row["updated_at"])} for row in items],
                  Risk=st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d"))
        else:
            st.caption("No cases are waiting for review.")


def overview():
    summary = call("GET", "reports/overview")
    counts = summary["actions"]
    total = sum(counts.values())
    cols = st.columns(4)
    cols[0].metric("Payments evaluated", f"{total:,}")
    cols[1].metric("Flagged", f"{counts['FLAG']:,}")
    cols[2].metric("Awaiting review", f"{summary['cases']['OPEN']:,}")
    cols[3].metric("In review", f"{summary['cases']['IN_REVIEW']:,}")

    st.subheader("Decision distribution")
    if total:
        chart = alt.Chart(pd.DataFrame([{"Decision": key, "Payments": value} for key, value in counts.items()]))
        st.altair_chart(
            chart.mark_bar(cornerRadiusEnd=6).encode(
                x=alt.X("Payments:Q", title="Payments", axis=alt.Axis(tickMinStep=1)),
                y=alt.Y("Decision:N", sort=list(ACTIONS), title=None),
                color=alt.Color("Decision:N", scale=alt.Scale(domain=list(ACTIONS), range=list(ACTIONS.values())),
                                legend=None),
                tooltip=["Decision:N", "Payments:Q"],
            ).properties(height=136),
            width="stretch",
        )
    else:
        st.info("Payments will appear once the simulator has sent a batch.")
    st.subheader("Recent decisions")
    decisions()


def decisions():
    search, action = st.columns([2, 1])
    query = search.text_input("Find a payment", placeholder="Account or transaction ID prefix", max_chars=100).strip()
    selected = action.selectbox("Decision", ["All decisions", *ACTIONS], key="decision-filter")
    filters = {"action": selected} if selected != "All decisions" else {}
    if query:
        filters["q"] = query
    page, previous = page_rows("decisions", filters)
    items = page["items"]
    if not items:
        st.info("No matching payments. Try a shorter ID or choose a different decision.")
        pagination("decisions", page, previous)
        return
    table([
        {"Account": row["account_id"], "Payment time": time_label(row["event_time"]),
         "Decision": row["action"], "Risk": row["risk_score"],
         "Amount (MAD)": row["features"].get("amount_minor", 0) / 100,
         "Signals": ", ".join(SIGNALS.get(signal, signal) for signal in row["reasons"]) or "None"}
        for row in items
    ], Risk=st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d"),
        **{"Amount (MAD)": st.column_config.NumberColumn(format="%.2f")})
    pagination("decisions", page, previous)

    with st.expander("Inspect a payment"):
        row = st.selectbox("Payment", items, format_func=lambda result: (
            f"{result['account_id']} · {result['action']} · {result['transaction_id'][:8]}"
        ))
        features = row["features"]
        a, b, c = st.columns(3)
        a.metric("Risk score", f"{row['risk_score']}/100")
        b.metric("Prior payments · 5 min", features.get("count_prior_5m", 0))
        c.metric("Prior spend · 5 min", f"{features.get('sum_prior_5m_minor', 0) / 100:,.2f} MAD")
        if row["reasons"]:
            st.write("Signals: " + ", ".join(SIGNALS.get(signal, signal) for signal in row["reasons"]))
        else:
            st.caption("No risk signals triggered.")
        st.caption(f"Transaction {row['transaction_id']} · {row['rules_version']}")


def cases():
    search, status_column = st.columns([2, 1])
    query = search.text_input("Find a case", placeholder="Account or case ID prefix", max_chars=100).strip()
    status = status_column.selectbox("Case status", list(STATUSES), format_func=STATUSES.get)
    filters = {"status": status}
    if query:
        filters["q"] = query
    page, previous = page_rows("cases", filters)
    items = page["items"]
    if not items:
        label = " match this search" if query else ""
        st.info(f"No {STATUSES[status].lower()} cases{label}.")
        pagination("cases", page, previous)
        return
    left, right = st.columns([1.25, 1])
    with left:
        st.caption("Highest-risk payments first")
        table([{"Case": row["case_id"][:8], "Account": row["account_id"],
                "Decision": row["action"], "Risk": row["risk_score"],
                "Last updated": time_label(row["updated_at"])} for row in items],
              Risk=st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d"))
        pagination("cases", page, previous)
        item = st.selectbox("Open case details", items, format_func=lambda row: (
            f"{row['case_id'][:8]} · {row['action']} · {row['risk_score']}/100"
        ))
    with right:
        with st.container(border=True):
            decision = call("GET", f"decisions/{item['decision_id']}")
            st.subheader(f"Case {item['case_id'][:8]}")
            st.markdown(f"**{STATUSES[item['status']]} · {decision['action']}**")
            st.caption(f"{decision['account_id']} · {time_label(decision['event_time'])}")
            a, b = st.columns(2)
            a.metric("Risk score", f"{decision['risk_score']}/100")
            b.metric("Payment amount", f"{decision['features'].get('amount_minor', 0) / 100:,.2f} MAD")
            for signal in decision["reasons"]:
                st.write(f"• {SIGNALS.get(signal, signal)}")
            if status in TRANSITIONS:
                with st.form(f"update-{item['case_id']}-{item['row_version']}"):
                    next_status = st.selectbox("Move case to", TRANSITIONS[status], format_func=STATUSES.get)
                    reason = st.text_area("Reason", max_chars=500)
                    if st.form_submit_button("Save case update", type="primary"):
                        try:
                            call("PATCH", f"cases/{item['case_id']}", json={
                                "status": next_status, "expected_version": item["row_version"],
                                "reason": reason.strip() or None,
                            })
                        except requests.HTTPError as error:
                            if error.response.status_code == 409:
                                st.session_state["case_conflict"] = True
                                st.rerun()
                            else:
                                raise
                        else:
                            st.session_state["case_update"] = f"Case {item['case_id'][:8]} moved to {STATUSES[next_status].lower()}."
                            st.rerun()
            with st.expander("Audit trail"):
                events = call("GET", f"cases/{item['case_id']}/audit")["items"]
                if not events:
                    st.caption("No case updates yet.")
                for event in events:
                    st.write(f"{STATUSES.get(event['previous_status'], 'Created')} → {STATUSES[event['new_status']]}")
                    st.caption(f"{time_label(event['occurred_at'])} · {event['actor_id']}")
                    if event["reason"]:
                        st.write(event["reason"])


def evaluation():
    evaluation = call("GET", "reports/evaluation")
    reconciliation = call("GET", "reports/reconciliation")
    results = evaluation["results"]
    totals = [row for row in results if row["scenario"] is None]
    if totals:
        version = st.selectbox("Rules and pipeline", [f"{row['rules_version']} / {row['pipeline_version']}" for row in totals])
        overall = next(row for row in totals if f"{row['rules_version']} / {row['pipeline_version']}" == version)
        errors = overall["false_positive"] + overall["false_negative"]
        a, b, c, d = st.columns(4)
        a.metric("Precision", percent(overall["precision"]))
        b.metric("Recall", percent(overall["recall"]))
        c.metric("False alerts", overall["false_positive"])
        d.metric("Errors", errors)
        st.caption(f"Labels available by {time_label(evaluation['as_of'])}")
        st.subheader("By scenario")
        table([
            {"Scenario": row["scenario"].replace("_", " ").title(), "Precision": percent(row["precision"]),
             "Recall": percent(row["recall"]), "Correct alerts": row["true_positive"],
             "False alerts": row["false_positive"], "Missed fraud": row["false_negative"]}
            for row in results
            if row["scenario"] and f"{row['rules_version']} / {row['pipeline_version']}" == version
        ])
    else:
        st.info("Performance metrics appear when synthetic labels become available.")
    st.subheader("Pipeline reconciliation")
    a, b, c = st.columns(3)
    a.metric("Archived payments", reconciliation["raw_records"])
    b.metric("Labeled decisions", evaluation["coverage"]["labeled_decisions"])
    c.metric("Unresolved", reconciliation["outcomes"].get("unresolved", 0))
    if reconciliation["outcomes"]:
        table([{"Outcome": key.replace("_", " ").title(), "Payments": count}
               for key, count in sorted(reconciliation["outcomes"].items())])


def history():
    report = call("GET", "reports/history")
    if not report["published_at"]:
        st.info("The first historical snapshot is still being published.")
        return
    st.caption(f"Snapshot published {time_label(report['published_at'])}")
    a, b = st.columns(2)
    a.metric("Evidence records", f"{report['evidence_records']:,}")
    b.metric("Decisions in snapshot", f"{report['decisions']:,}")
    if not report["hourly"]:
        st.info("The latest snapshot has no scored payments.")
        return
    st.subheader("Payment decisions by event hour")
    data = pd.DataFrame(report["hourly"]).rename(columns={"hour": "Hour", "action": "Decision", "payments": "Payments"})
    ordered = [time_label(hour) for hour in sorted(data["Hour"].unique())]
    data["Hour"] = data["Hour"].map(time_label)
    st.altair_chart(alt.Chart(data).mark_bar().encode(
        x=alt.X("Hour:O", sort=ordered, title="Event hours with activity", axis=alt.Axis(labelAngle=-32)),
        y="Payments:Q",
        color=alt.Color("Decision:N", scale=alt.Scale(domain=list(ACTIONS), range=list(ACTIONS.values()))),
        tooltip=["Hour:O", "Decision:N", "Payments:Q"],
    ).properties(height=260), width="stretch")


def rule_simulator():
    presets = {
        "Account takeover": (900.0, 4, True, True),
        "Card testing": (2.0, 6, True, False),
        "Routine payment": (125.0, 0, False, False),
    }
    preset = st.selectbox("Scenario preset", list(presets))
    amount, prior, device, country = presets[preset]
    left, right = st.columns([1, 1])
    with left, st.container(border=True):
        st.subheader("Payment inputs")
        with st.form(f"scenario-{preset}"):
            amount = st.number_input("Payment amount (MAD)", min_value=0.01, max_value=10_000_000.0,
                                     value=amount, format="%.2f", step=10.0, key=f"amount-{preset}")
            prior = st.number_input("Prior payments in 5 minutes", min_value=0, max_value=10000,
                                    value=prior, key=f"prior-{preset}")
            device = st.toggle("Unfamiliar device", value=device, key=f"device-{preset}")
            country = st.toggle("Country changed", value=country, key=f"country-{preset}")
            if st.form_submit_button("Run simulation", type="primary"):
                scenario = {"amount_minor": round(amount * 100), "prior_payments": prior,
                            "new_device": device, "country_change": country}
                result = call("POST", "tools/simulate", json=scenario)
                st.session_state["simulation"] = (preset, scenario, result)
    with right, st.container(border=True):
        st.subheader("Decision preview")
        saved = st.session_state.get("simulation")
        if not saved or saved[0] != preset:
            st.info("Run the scenario to see the score and each rule's contribution.")
            return
        _, inputs, result = saved
        a, b = st.columns(2)
        a.metric("Risk score", f"{result['risk_score']}/100")
        b.metric("Decision", result["action"])
        st.progress(result["risk_score"])
        st.caption(f"{result['rules_version']} · {inputs['amount_minor'] / 100:,.2f} MAD · "
                   f"{inputs['prior_payments']} prior payments")
        if result["signals"]:
            table([{"Triggered rule": SIGNALS[item["code"]], "Points": item["points"]} for item in result["signals"]])
        else:
            st.caption("No risk rules fired for this payment.")


def trace_payment():
    latest = call("GET", "decisions", params={"limit": 1})["items"]
    if latest:
        st.button("Use latest payment", icon=":material/history:",
                  on_click=st.session_state.__setitem__, args=("trace_id", latest[0]["transaction_id"]))
    with st.form("trace-form"):
        value = st.text_input("Transaction ID", key="trace_id", max_chars=36,
                              placeholder="Paste a payment transaction UUID")
        submitted = st.form_submit_button("Trace payment", type="primary")
    if submitted:
        st.session_state.pop("trace_result", None)
        try:
            transaction_id = str(UUID(value.strip()))
        except ValueError:
            st.warning("Enter a complete transaction UUID.")
            return
        try:
            result = call("GET", f"tools/trace/{transaction_id}")
        except requests.HTTPError as error:
            if error.response.status_code == 404:
                st.info("No scoring or archive records were found for that transaction.")
                return
            raise
        st.session_state["trace_result"] = (transaction_id, result)

    selected = st.session_state.get("trace_result")
    if not selected:
        return
    transaction_id, result = selected
    st.code(transaction_id, language=None)
    a, b, c = st.columns(3)
    a.metric("Decisions stored", len(result["decisions"]))
    b.metric("Review cases", len(result["cases"]))
    c.metric("Archived receipts", len(result["receipts"]))
    decisions_tab, cases_tab, receipts_tab = st.tabs(["Decisions", "Cases", "Receipts"])
    with decisions_tab:
        if result["decisions"]:
            table([{"Account": row["account_id"], "Decision": row["action"], "Risk": row["risk_score"],
                    "Stored": time_label(row["persisted_at"])} for row in result["decisions"]])
        else:
            st.info("No stored decision.")
    with cases_tab:
        if result["cases"]:
            table([{"Case ID": row["case_id"], "Status": STATUSES[row["status"]],
                    "Updated": time_label(row["updated_at"])} for row in result["cases"]])
        else:
            st.info("No associated review case.")
    with receipts_tab:
        if result["receipts"]:
            table([{"Partition": row["partition_id"], "Offset": row["message_offset"],
                    "Outcome": row["outcome"].replace("_", " ").title()} for row in result["receipts"]])
        else:
            st.info("No archived receipts yet.")


def tools():
    tool = st.radio("Tool", ("Rule simulator", "Evidence trace"), key="active_tool", horizontal=True)
    if tool == "Rule simulator":
        rule_simulator()
    else:
        trace_payment()


def account():
    profile = st.session_state["profile"]
    with st.container(border=True):
        st.subheader("Analyst profile")
        st.caption(f"Demo workspace · {profile.get('actor_id', 'demo-analyst')}")
        with st.form("profile-form"):
            name = st.text_input("Display name", value=profile["display_name"], max_chars=50)
            zone, start = st.columns(2)
            timezone = zone.selectbox("Time zone", TIMEZONES, index=TIMEZONES.index(profile["timezone"]))
            choices = [page for page in PAGES if page != "Account"]
            start_page = start.selectbox("Start page", choices, index=choices.index(profile["start_page"]))
            if st.form_submit_button("Save profile", type="primary"):
                if not name.strip():
                    st.warning("Enter a display name.")
                    return
                st.session_state["profile"] = call("PUT", "me", json={
                    "display_name": name.strip(), "timezone": timezone, "start_page": start_page,
                })
                st.session_state["profile_saved"] = True
                st.rerun()


PAGES = {
    "Home": ("Home", "", ":material/home:", home),
    "Payment monitor": ("Payment monitoring", "See recent decisions and the signals behind each payment.", ":material/monitoring:", overview),
    "Review queue": ("Review queue", "Inspect priority alerts and record case updates.", ":material/fact_check:", cases),
    "Rule evaluation": ("Rule evaluation", "See which scenarios the fraud rules caught or missed.", ":material/insights:", evaluation),
    "History": ("Payment history", "Explore archived decisions by event hour.", ":material/history:", history),
    "Tools": ("Investigation tools", "Test a synthetic scenario or trace an existing payment.", ":material/handyman:", tools),
    "Account": ("Account settings", "Manage the profile and preferences for this demo analyst.", ":material/account_circle:", account),
}

st.set_page_config(page_title="FraudStream", page_icon="💠", layout="wide")
st.html(ROOT / "workspace.css")
if "profile" not in st.session_state:
    try:
        st.session_state["profile"] = call("GET", "me")
    except requests.RequestException:
        st.session_state["profile"] = DEFAULT_PROFILE
profile = st.session_state["profile"]
page = st.session_state.setdefault("page", profile["start_page"])

with st.sidebar:
    st.html('<div class="fs-brand"><span class="fs-mark">F</span>FraudStream</div>')
    st.divider()
    st.html('<div class="fs-sidebar-label">Workspace</div>')
    for name, (_, _, icon, _) in PAGES.items():
        if name != "Account":
            st.button(name, key=f"nav-{name}", icon=icon, width="stretch",
                      type="primary" if page == name else "secondary", on_click=navigate, args=(name,))
    st.divider()
    initials = "".join(word[0] for word in profile["display_name"].split()[:2]).upper()
    st.html(f'<div class="fs-user"><span class="fs-avatar">{html.escape(initials)}</span>'
            f'<div><strong>{html.escape(profile["display_name"])}</strong><small>Demo analyst</small></div></div>')
    st.button("Account", key="nav-Account", icon=":material/account_circle:", width="stretch",
              type="primary" if page == "Account" else "secondary", on_click=navigate, args=("Account",))

title, description, _, render = PAGES[page]
if page != "Home":
    st.html(f'<header class="fs-page"><h1>{title}</h1><p>{description}</p></header>')
if st.session_state.pop("profile_saved", False):
    st.success("Profile saved.")
if message := st.session_state.pop("case_update", None):
    st.success(message)
if st.session_state.pop("case_conflict", False):
    st.warning("This case was updated by another reviewer. The queue has been refreshed.")
try:
    render()
except requests.HTTPError as error:
    if error.response.status_code == 401:
        st.error("The console could not authenticate with the API.")
    else:
        st.error(f"The API could not complete this request (HTTP {error.response.status_code}).")
except requests.RequestException:
    st.error("The FraudStream API is unavailable. Refresh once the connection is restored.")
