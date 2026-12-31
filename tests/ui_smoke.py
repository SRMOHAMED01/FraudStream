"""Exercise the Streamlit console against a running synthetic demo from its UI container."""

import os

import requests
from streamlit.testing.v1 import AppTest


def check(app):
    assert not app.exception, [element.message for element in app.exception]
    assert not app.error, [element.value for element in app.error]


def labeled(controls, label):
    return next(control for control in controls if control.label == label)


def main():
    app = AppTest.from_file("/app/app.py", default_timeout=25).run()
    check(app)
    labeled(app.button, "Home").click().run()
    check(app)
    assert labeled(app.button, "Open review queue")
    labeled(app.button, "Try the rule simulator").click().run()
    check(app)
    labeled(app.button, "Run simulation").click().run()
    check(app)
    assert labeled(app.metric, "Risk score").value == "100/100"
    labeled(app.radio, "Tool").set_value("Evidence trace").run()
    labeled(app.button, "Use latest payment").click().run()
    labeled(app.button, "Trace payment").click().run()
    check(app)
    assert int(labeled(app.metric, "Decisions stored").value) >= 1

    headers = {"Authorization": f"Bearer {os.environ['API_DEMO_TOKEN']}"}
    base = f"{os.environ['FRAUDSTREAM_API_URL']}/v1"
    before = requests.get(f"{base}/me", headers=headers, timeout=5)
    before.raise_for_status()
    try:
        labeled(app.button, "Account").click().run()
        check(app)
        labeled(app.text_input, "Display name").set_value("Console test analyst")
        labeled(app.selectbox, "Time zone").set_value("Africa/Casablanca")
        labeled(app.selectbox, "Start page").set_value("History")
        labeled(app.button, "Save profile").click().run()
        check(app)
        assert any("Profile saved" in message.value for message in app.success)
        profile = requests.get(f"{base}/me", headers=headers, timeout=5).json()
        assert profile["display_name"] == "Console test analyst" and profile["timezone"] == "Africa/Casablanca"
        fresh = AppTest.from_file("/app/app.py", default_timeout=25).run()
        check(fresh)
        assert profile["start_page"] == "History" and labeled(fresh.metric, "Decisions in snapshot")
    finally:
        requests.put(f"{base}/me", json=before.json(), headers=headers, timeout=5).raise_for_status()

    labeled(app.button, "Payment monitor").click().run()
    check(app)
    labeled(app.text_input, "Find a payment").set_value("no-matching-account").run()
    check(app)
    assert any("No matching payments" in element.value for element in app.info)
    labeled(app.text_input, "Find a payment").set_value("").run()
    check(app)
    assert app.dataframe

    labeled(app.button, "Review queue").click().run()
    check(app)
    selected = labeled(app.selectbox, "Open case details").value
    labeled(app.text_input, "Find a case").set_value(selected["case_id"][:8]).run()
    check(app)
    assert labeled(app.selectbox, "Open case details").value["case_id"] == selected["case_id"]
    labeled(app.text_area, "Reason").set_value("Synthetic dashboard verification")
    labeled(app.button, "Save case update").click().run()
    check(app)
    assert any("moved to in review" in element.value for element in app.success)

    endpoint = f"{os.environ['FRAUDSTREAM_API_URL']}/v1/cases/{selected['case_id']}/audit"
    response = requests.get(endpoint, headers=headers, timeout=5)
    response.raise_for_status()
    assert response.json()["items"][0]["reason"] == "Synthetic dashboard verification"

    for page in ("Rule evaluation", "History"):
        labeled(app.button, page).click().run()
        check(app)
    print("Home, account persistence, both tools, all dashboard views, and the audited case update passed.")


if __name__ == "__main__":
    main()
