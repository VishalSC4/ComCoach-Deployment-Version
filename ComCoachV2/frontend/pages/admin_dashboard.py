import base64
from pathlib import Path
import os
from PIL import Image
import streamlit as st
import pandas as pd
import requests

API_URL = os.getenv("COMCOACH_API_URL", "http://localhost:8000").rstrip("/")

logo_path = Path(__file__).parent.parent / "assets" / "UNext_Logo.png"

st.set_page_config(
    page_title="Admin Dashboard - ComCoach AI",
    layout="wide",
    initial_sidebar_state="expanded"
)

logo = Image.open(logo_path)
logo_image = logo.resize((500, 200))
if hasattr(st, "logo"):
    st.logo(logo_image)
else:
    logo_b64 = base64.b64encode(logo_path.read_bytes()).decode("utf-8")
    st.markdown(
        f"""
        <style>
        [data-testid="stSidebarNav"] {{
            padding-top: 110px;
        }}
        [data-testid="stSidebarNav"]::before {{
            content: "";
            position: absolute;
            top: 18px;
            left: 18px;
            width: 160px;
            height: 52px;
            background: url("data:image/png;base64,{logo_b64}") no-repeat left center;
            background-size: contain;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _auth_headers():
    token = st.session_state.get("admin_token", "").strip()
    return {"x-admin-token": token} if token else {}


def _get(path: str):
    return requests.get(f"{API_URL}{path}", headers=_auth_headers(), timeout=20)


def _delete(path: str):
    return requests.delete(f"{API_URL}{path}", headers=_auth_headers(), timeout=20)


def _put(path: str):  #v2upgrades
    return requests.put(f"{API_URL}{path}", headers=_auth_headers(), timeout=20)  #v2upgrades


st.title("Admin Dashboard")

if "admin_token" not in st.session_state:
    st.session_state.admin_token = ""

st.sidebar.subheader("Admin Access")
st.session_state.admin_token = st.sidebar.text_input(
    "Admin Token",
    type="password",
    value=st.session_state.admin_token
)

if not st.session_state.admin_token.strip():
    st.info("Enter your admin token in the sidebar to load dashboard data.")
    st.stop()

# overview = _get("/admin/overview")
# if overview.status_code != 200:
#     st.error("Unauthorized or admin API unavailable.")
#     st.caption(f"Details: {overview.text}")
#     st.stop()

# data = overview.json() 
#deployement fix - added check for empty response to prevent JSON decode errors (62-73)
overview = _get("/admin/overview")
if overview.status_code != 200:
    st.error("Unauthorized or admin API unavailable.")
    st.caption(f"Details: {overview.text}")
    st.stop()

if not overview.text.strip():
    st.error("API returned an empty response.")
    st.caption(f"Status: {overview.status_code} | URL: {overview.url}")
    st.stop()

data = overview.json()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Trainers", data["trainers"])
col2.metric("Tests", data["tests"])
col3.metric("Participants", data["participants"])
col4.metric("Completed", data["completed_submissions"])

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["Trainers", "Tests", "Participants"])  #v2upgrades

with tab1:
    st.markdown("### Create Trainer")
    c1, c2 = st.columns(2)  #v2upgrades
    trainer_email = c1.text_input("Trainer Email", key="admin_create_trainer_email")
    trainer_password = c2.text_input(
        "Trainer Password",
        type="password",
        key="admin_create_trainer_password"
    )

    if st.button("Create Trainer", key="admin_create_trainer_btn"):
        if not trainer_email.strip() or not trainer_password.strip():  #v2upgrades
            st.warning("Email and password are required.")  #v2upgrades
        else:
            create_resp = requests.post(
                f"{API_URL}/admin/trainers",
                headers=_auth_headers(),
                json={
                    "email": trainer_email.strip(),
                    "password": trainer_password
                },
                timeout=20
            )
            if create_resp.status_code == 200:
                created = create_resp.json()
                st.success(
                    f"Trainer created: {created['name']} "
                    f"(ID: {created['trainer_id']}, Email: {created['email']})"
                )
                st.rerun()
            else:
                st.error("Failed to create trainer.")
                st.caption(create_resp.text)

    st.markdown("---")
    st.markdown("### Existing Trainers")
    trainers_resp = _get("/admin/trainers")
    if trainers_resp.status_code == 200:
        trainers = trainers_resp.json()
        if trainers:
            df = pd.DataFrame(trainers)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("### Trainer Status Control")  #v2upgrades
            trainer_options = {  #v2upgrades
                f"{t['name']} ({t['email']}) [ID: {t['id']}]": t["id"]
                for t in trainers
            }
            selected_trainer = st.selectbox(
                "Select trainer",
                list(trainer_options.keys())  #v2upgrades
            )
            selected_trainer_id = trainer_options[selected_trainer]  #v2upgrades
            selected_trainer_obj = next((t for t in trainers if t["id"] == selected_trainer_id), None)  #v2upgrades
            current_status = selected_trainer_obj.get("is_active", True) if selected_trainer_obj else True  #v2upgrades
            st.caption(f"Current status: {'Active' if current_status else 'Inactive'}")  #v2upgrades

            if st.button("Mark Inactive", key="admin_mark_inactive"):  #v2upgrades
                trainer_id = trainer_options[selected_trainer]  #v2upgrades
                status_resp = _put(f"/admin/trainers/{trainer_id}/deactivate")  #v2upgrades
                if status_resp.status_code == 200:  #v2upgrades
                    st.success("Trainer marked inactive.")  #v2upgrades
                    st.rerun()
                else:
                    st.error("Failed to mark trainer inactive.")  #v2upgrades
                    st.caption(status_resp.text)  #v2upgrades

            if st.button("Mark Active", key="admin_mark_active"):  #v2upgrades
                trainer_id = trainer_options[selected_trainer]  #v2upgrades
                status_resp = _put(f"/admin/trainers/{trainer_id}/activate")  #v2upgrades
                if status_resp.status_code == 200:  #v2upgrades
                    st.success("Trainer marked active.")  #v2upgrades
                    st.rerun()  #v2upgrades
                else:  #v2upgrades
                    st.error("Failed to mark trainer active.")  #v2upgrades
                    st.caption(status_resp.text)  #v2upgrades
        else:
            st.info("No trainers found.")
    else:
        st.error("Failed to load trainers.")
        st.caption(trainers_resp.text)

with tab2:
    tests_resp = _get("/admin/tests")
    if tests_resp.status_code == 200:
        tests = tests_resp.json()
        if tests:
            df = pd.DataFrame(tests)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("### Delete Test")
            delete_options = {
                f"{t.get('test_title', t.get('training_name', 'Untitled'))} ({t['test_code']}) [ID: {t['id']}]": t["id"]  #v2upgrades
                for t in tests
            }
            selected = st.selectbox("Select test to delete", list(delete_options.keys()))
            if st.button("Delete Selected Test"):
                test_id = delete_options[selected]
                delete_resp = _delete(f"/admin/tests/{test_id}")
                if delete_resp.status_code == 200:
                    st.success("Test deleted successfully.")
                    st.rerun()
                else:
                    st.error("Failed to delete test.")
                    st.caption(delete_resp.text)
        else:
            st.info("No tests found.")
    else:
        st.error("Failed to load tests.")
        st.caption(tests_resp.text)

with tab3:  #v2upgrades
    participants_resp = _get("/admin/participants")  #v2upgrades
    if participants_resp.status_code == 200:  #v2upgrades
        participants = participants_resp.json()  #v2upgrades
        if participants:  #v2upgrades
            df = pd.DataFrame(participants)  #v2upgrades
            st.dataframe(df, use_container_width=True, hide_index=True)  #v2upgrades
        else:  #v2upgrades
            st.info("No participants found.")  #v2upgrades
    else:  #v2upgrades
        st.error("Failed to load participants.")  #v2upgrades
        st.caption(participants_resp.text)  #v2upgrades
