# frontend/pages/trainer_dashboard.py
import base64
import os
import streamlit as st
import requests
import pandas as pd
from pathlib import Path
from PIL import Image

API_URL = os.getenv("COMCOACH_API_URL", "http://localhost:8000").rstrip("/")
DOWNLOAD_URL = os.getenv("COMCOACH_DOWNLOAD_URL", API_URL.rsplit("/api", 1)[0] if API_URL.endswith("/api") else API_URL)

#st.set_page_config(page_title="Trainer Dashboard", page_icon="👨‍🏫", layout="wide")

logo_path = Path(__file__).parent.parent / "assets" / "UNext_Logo.png"

st.set_page_config(
    page_title="Trainer Dashboard - ComCoach AI",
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

def render_feedback(text: str, color: str):
    """Render numbered feedback points as styled cards."""
    import re
    
    # Parse numbered lines
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    bg_color = "#e8f5e9" if color == "green" else "#fff3e0"
    border_color = "#4caf50" if color == "green" else "#ff9800"
    
    for line in lines:
        # Remove number prefix like "1. "
        line = re.sub(r'^\d+[\.\)]\s*', '', line)
        
        # Split on " – " or " - "
        if ' – ' in line:
            title, body = line.split(' – ', 1)
        elif ' - ' in line:
            title, body = line.split(' - ', 1)
        else:
            title, body = line, ''
        
        st.markdown(
            f"""<div style="
                background:{bg_color};
                border-left:4px solid {border_color};
                border-radius:8px;
                padding:14px 18px;
                margin-bottom:12px;
            ">
            <div style="font-weight:700;color:#222;font-size:15px;margin-bottom:4px">{title}</div>
            <div style="color:#555;font-size:14px">{body}</div>
            </div>""",
            unsafe_allow_html=True
        )

def render_skill_feedback(text: str):  #v2upgrades
    """Render rubric-wise skill feedback as separate cards."""  #v2upgrades
    import re  #v2upgrades

    normalized = text.replace("**", "").replace("__", "").strip()  #v2upgrades
    blocks = [b.strip() for b in re.split(r"\n\s*\n", normalized) if b.strip()]  #v2upgrades

    if not blocks:  #v2upgrades
        st.write("_No skill feedback available_")  #v2upgrades
        return  #v2upgrades

    for block in blocks:  #v2upgrades
        cleaned = re.sub(r"^[-•*]\s*", "", block.strip())  #v2upgrades
        compact = " ".join(line.strip() for line in cleaned.splitlines() if line.strip())  #v2upgrades

        if re.fullmatch(r"(?i)skill\s*feedback:?", compact):  #v2upgrades
            continue  #v2upgrades

        heading_matches = list(re.finditer(r"([A-Z][A-Za-z&\-/\s]{2,}?):", compact))  #v2upgrades
        entries = []  #v2upgrades

        if len(heading_matches) >= 2 or (heading_matches and heading_matches[0].start() == 0):  #v2upgrades
            for idx, match in enumerate(heading_matches):  #v2upgrades
                key_point = match.group(1).strip()  #v2upgrades
                body_start = match.end()  #v2upgrades
                body_end = heading_matches[idx + 1].start() if idx + 1 < len(heading_matches) else len(compact)  #v2upgrades
                details = compact[body_start:body_end].strip()  #v2upgrades
                if key_point:  #v2upgrades
                    entries.append((key_point, details))  #v2upgrades
        elif ":" in compact:  #v2upgrades
            key_point, details = compact.split(":", 1)  #v2upgrades
            entries.append((key_point.strip(), details.strip()))  #v2upgrades
        else:  #v2upgrades
            entries.append((compact, ""))  #v2upgrades

        for key_point, details in entries:  #v2upgrades
            st.markdown(  #v2upgrades
                f"""<div style="
                    background:#eef2ff;
                    border-left:4px solid #3b82f6;
                    border-radius:8px;
                    padding:14px 18px;
                    margin-bottom:12px;
                ">
                <div style="font-weight:700;color:#222;font-size:15px;margin-bottom:4px">{key_point}</div>
                <div style="color:#555;font-size:14px">{details}</div>
                </div>""",
                unsafe_allow_html=True
            )

def login_trainer(email, password):
    response = requests.post(
        f"{API_URL}/trainer/login",
        json={"email": email, "password": password}
    )
    return response

def register_trainer(name, email, password):
    response = requests.post(
        f"{API_URL}/trainer/register",
        json={"name": name, "email": email, "password": password}
    )
    return response

def create_test(trainer_id, test_data):
    response = requests.post(
        f"{API_URL}/trainer/create-test?trainer_id={trainer_id}",
        json=test_data
    )
    return response

def update_test_code(trainer_id, test_id, new_test_code):  #v2upgrades
    response = requests.put(  #v2upgrades
        f"{API_URL}/trainer/update-test-code/{test_id}?trainer_id={trainer_id}",  #v2upgrades
        json={"new_test_code": new_test_code}  #v2upgrades
    )  #v2upgrades
    return response  #v2upgrades

def update_test(trainer_id, test_id, test_data):  #v2upgrades
    response = requests.put(  #v2upgrades
        f"{API_URL}/trainer/update-test/{test_id}?trainer_id={trainer_id}",  #v2upgrades
        json=test_data  #v2upgrades
    )  #v2upgrades
    return response  #v2upgrades

def get_trainer_tests(trainer_id):
    response = requests.get(f"{API_URL}/trainer/tests/{trainer_id}")
    return response

def get_test_stats(test_code):
    response = requests.get(f"{API_URL}/dashboard/stats/{test_code}")
    return response

def main():
    st.title("👨‍🏫 Trainer Dashboard")

    # Session state
    if 'trainer_logged_in' not in st.session_state:
        st.session_state.trainer_logged_in = False

    # Login/Register
    if not st.session_state.trainer_logged_in:
        tab1 = st.tabs(["Login"])

        with tab1[0]:
            st.subheader("Login")
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")

            if st.button("Login"):
                response = login_trainer(email, password)
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.trainer_logged_in = True
                    st.session_state.trainer_id = data['trainer_id']
                    st.session_state.trainer_name = data['name']
                    st.session_state.trainer_role = data.get('role', 'trainer')  #v2upgrades
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")

        # with tab2:
        #    st.subheader("Register")
        #    name = st.text_input("Name", key="reg_name")
        #    email = st.text_input("Email", key="reg_email")
        #    password = st.text_input("Password", type="password", key="reg_password")

        #   if st.button("Register"):
        #        response = register_trainer(name, email, password)
        #       if response.status_code == 200:
        #            st.success("Registration successful! Please login.")
        #        else:
        #            st.error("Registration failed")

    else:
        # Logged in view
        st.sidebar.success(f"Welcome, {st.session_state.trainer_name}!")
        if st.sidebar.button("Logout"):
            st.session_state.trainer_logged_in = False
            st.rerun()

        tab1, tab2 = st.tabs(["Create Test", "View Tests"])

        with tab1:
            st.subheader("Create New Test")

            #training_name = st.text_input("Training Name", placeholder="e.g., Customer Service Communication")
            test_title = st.text_input("Test Title", placeholder="e.g., Customer Service Communication")  #v2upgrades
            
            scenario = st.text_area(
                "Scenario",
                placeholder="e.g., Explain a delayed bug fix to an upset client.",
                height=100
            )
            
            difficulty = st.selectbox("Difficulty Level", ["Easy", "Medium", "Hard"])
            
            st.write("**Define Rubric** (Skill: Max Points)")
            
            DEFAULT_SKILLS = [
                "Select a skill...", "Clarity", "Professional Tone", "Structure",
                "Confidence", "Customer Empathy", "Logical Flow", "Problem Solving",
                "Vocabulary", "Conciseness", "Accountability",
                "Integrity", "Ownership", "Adaptability", "Critical Thinking", "Other (custom)"
            ]

            st.markdown("---")
            st.write("**📝 Define Rubric with Descriptions**")
            st.caption("Add skills with optional evaluation guidelines")

            num_skills = st.number_input("Number of Skills", min_value=1, max_value=10, value=3)

            rubric = {}
            rubric_descriptions = {}  # ← NEW
            
            for i in range(int(num_skills)):
                st.markdown(f"#### Skill {i+1}")
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    dropdown = st.selectbox(
                        "Skill name",
                        DEFAULT_SKILLS,
                        key=f"dd_{i}",
                        label_visibility="collapsed"
                    )
                
                with col2:
                    manual = st.text_input(
                        "Custom name",
                        key=f"man_{i}",
                        placeholder="Custom skill name",
                        label_visibility="collapsed"
                    )
                
                with col3:
                    points = st.number_input(
                        "Max pts",
                        min_value=1,
                        max_value=20,
                        value=10,
                        key=f"pts_{i}",
                        label_visibility="collapsed"
                    )
                
                # Skill name logic
                if manual.strip():
                    skill = manual.strip()
                elif dropdown not in ("Select a skill...", "Other (custom)"):
                    skill = dropdown
                else:
                    skill = None
                
                if skill:
                    rubric[skill] = points
                    
                    # ← NEW: Add description
                    desc = st.text_area(
                        f"Evaluation guidelines for {skill} (optional)",
                        key=f"desc_{i}",
                        placeholder=(
                            "e.g., For Clarity: Assess word choice, pronunciation, "
                            "and how easy it is to understand the message"
                        ),
                        height=60
                    )
                    if desc.strip():
                        rubric_descriptions[skill] = desc.strip()
                
                st.markdown("---")
            
            if "creating_test" not in st.session_state:
                st.session_state.creating_test = False
            
            if st.button("Create Test", type="primary", disabled=st.session_state.creating_test):
                st.session_state.creating_test = True
                if test_title and scenario and rubric:  #v2upgrades
                    test_data = {
                        "test_title": test_title,  #v2upgrades
                        "scenario": scenario,
                        "rubric": rubric,
                        "rubric_descriptions": rubric_descriptions, 
                        "difficulty_level": difficulty
                    }
                    response = create_test(st.session_state.trainer_id, test_data)
                    if response.status_code == 200:
                        st.session_state.creating_test = False
                        data = response.json()
                        st.success(f"✅ Test created successfully!")
                        st.info(f"**Test Code:** `{data['test_code']}`")
                        #st.code(f"http://localhost:8501?test={data['test_code']}", language="text")
                    else:
                        st.error("Test creation failed")
                else:
                    st.warning("Please fill all fields")
        
        with tab2:
            st.subheader("Your Tests")

            # Safety check
            if 'trainer_id' not in st.session_state:
                st.warning("Please log in first")
                return

            r = get_trainer_tests(st.session_state.trainer_id)
            if r.status_code != 200:
                st.error("Failed to load tests")
                return

            tests = r.json()
            if not tests:
                st.info("📝 No tests created yet. Create your first test in the 'Create Test' tab!")
                return

            for test in tests:
                with st.expander(f"{test.get('test_title', test.get('training_name', 'Untitled'))} ({test['test_code']})"):  #v2upgrades
                    # Test header
                    st.markdown("---")
                    test_header = (
                        f"### 📋 {test['training_name']}\n\n"
                        f"**Code:** `{test['test_code']}` | "
                        f"**Difficulty:** {test['difficulty_level']} | "
                        f"**Created:** {test['created_at']}"  #v2upgrades
                    )
                    st.markdown(test_header)
                    can_edit = test.get("can_edit", True)  #v2upgrades
                    has_participants = test.get("has_participants", False)  #v2upgrades
                    if has_participants:  #v2upgrades
                        st.warning("This test is locked for trainer edits because at least one participant has already started it.")  #v2upgrades
                    else:  #v2upgrades
                        st.success("This test can still be edited by the trainer because no participant has started it yet.")  #v2upgrades

                    st.info("Only admins can delete tests.")  #v2upgrades

                    st.markdown("#### Edit Test Details")  #v2upgrades
                    edited_title = st.text_input(  #v2upgrades
                        "Test title",  #v2upgrades
                        value=test.get("test_title", test.get("training_name", "")),  #v2upgrades
                        key=f"edit_title_{test['id']}",  #v2upgrades
                        disabled=not can_edit  #v2upgrades
                    )  #v2upgrades
                    edited_scenario = st.text_area(  #v2upgrades
                        "Scenario",  #v2upgrades
                        value=test.get("scenario", ""),  #v2upgrades
                        key=f"edit_scenario_{test['id']}",  #v2upgrades
                        height=120,  #v2upgrades
                        disabled=not can_edit  #v2upgrades
                    )  #v2upgrades
                    edited_difficulty = st.selectbox(  #v2upgrades
                        "Difficulty Level",  #v2upgrades
                        ["Easy", "Medium", "Hard"],  #v2upgrades
                        index=["Easy", "Medium", "Hard"].index(test.get("difficulty_level", "Easy")) if test.get("difficulty_level", "Easy") in ["Easy", "Medium", "Hard"] else 0,  #v2upgrades
                        key=f"edit_difficulty_{test['id']}",  #v2upgrades
                        disabled=not can_edit  #v2upgrades
                    )  #v2upgrades

                    edited_rubric = {}  #v2upgrades
                    edited_rubric_descriptions = {}  #v2upgrades
                    st.markdown("#### Edit Rubric")  #v2upgrades
                    for idx, (skill, pts) in enumerate(test['rubric'].items()):  #v2upgrades
                        skill_col1, skill_col2 = st.columns([2, 1])  #v2upgrades
                        with skill_col1:  #v2upgrades
                            updated_skill = st.text_input(  #v2upgrades
                                f"Skill {idx + 1}",  #v2upgrades
                                value=skill,  #v2upgrades
                                key=f"edit_skill_{test['id']}_{idx}",  #v2upgrades
                                disabled=not can_edit  #v2upgrades
                            )  #v2upgrades
                        with skill_col2:  #v2upgrades
                            updated_points = st.number_input(  #v2upgrades
                                f"Max pts {idx + 1}",  #v2upgrades
                                min_value=1,  #v2upgrades
                                max_value=20,  #v2upgrades
                                value=int(pts),  #v2upgrades
                                key=f"edit_pts_{test['id']}_{idx}",  #v2upgrades
                                disabled=not can_edit  #v2upgrades
                            )  #v2upgrades
                        updated_skill = updated_skill.strip()  #v2upgrades
                        if updated_skill:  #v2upgrades
                            edited_rubric[updated_skill] = int(updated_points)  #v2upgrades
                            updated_description = st.text_area(  #v2upgrades
                                f"Guidelines for {updated_skill}",  #v2upgrades
                                value=(test.get("rubric_descriptions") or {}).get(skill, ""),  #v2upgrades
                                key=f"edit_desc_{test['id']}_{idx}",  #v2upgrades
                                height=70,  #v2upgrades
                                disabled=not can_edit  #v2upgrades
                            )  #v2upgrades
                            if updated_description.strip():  #v2upgrades
                                edited_rubric_descriptions[updated_skill] = updated_description.strip()  #v2upgrades

                    if st.button("Save Test Changes", key=f"save_test_{test['id']}", disabled=not can_edit):  #v2upgrades
                        if not edited_title.strip() or not edited_scenario.strip() or not edited_rubric:  #v2upgrades
                            st.warning("Test title, scenario, and at least one rubric skill are required.")  #v2upgrades
                        else:  #v2upgrades
                            resp = update_test(  #v2upgrades
                                st.session_state.trainer_id,  #v2upgrades
                                test["id"],  #v2upgrades
                                {  #v2upgrades
                                    "test_title": edited_title.strip(),  #v2upgrades
                                    "scenario": edited_scenario.strip(),  #v2upgrades
                                    "rubric": edited_rubric,  #v2upgrades
                                    "rubric_descriptions": edited_rubric_descriptions,  #v2upgrades
                                    "difficulty_level": edited_difficulty,  #v2upgrades
                                }  #v2upgrades
                            )  #v2upgrades
                            if resp.status_code == 200:  #v2upgrades
                                st.success("Test updated.")  #v2upgrades
                                st.rerun()  #v2upgrades
                            else:  #v2upgrades
                                st.error(f"Could not update test: {resp.text}")  #v2upgrades

                    st.markdown("#### Edit Test Code")  #v2upgrades
                    new_code = st.text_input("New test code", value=test["test_code"], key=f"new_code_{test['id']}", disabled=not can_edit)  #v2upgrades
                    if st.button("Update Test Code", key=f"update_code_{test['id']}", disabled=not can_edit):  #v2upgrades
                        resp = update_test_code(st.session_state.trainer_id, test["id"], new_code.strip())  #v2upgrades
                        if resp.status_code == 200:  #v2upgrades
                            st.success("Test code updated.")  #v2upgrades
                            st.rerun()  #v2upgrades 
                        else:
                            st.error(f"Could not update test code: {resp.text}")  #v2upgrades
                    # Test details in columns
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.write("**Scenario:**")
                        st.info(test['scenario'])
                    with col2:
                        st.write("**Rubric:**")
                        for skill, pts in test['rubric'].items():
                            st.write(f"• {skill}: {pts} pts")
                    
                    st.markdown("---")
                    
                    try:
                        # Get stats
                        sr = get_test_stats(test['test_code'])
                        if sr.status_code != 200:
                            st.error(f"Failed to load stats for test {test['test_code']}")
                            continue
                        
                        stats = sr.json()
                        
                        # Summary metrics
                        st.subheader("📊 Summary")
                        m1, m2, m3 = st.columns(3)
                        m1.metric("Participants", stats['total_participants'])
                        
                        if stats['total_participants'] == 0:
                            st.info("👥 No participants yet. Share this test code with your participants!")
                            st.code(test['test_code'], language="text")
                            continue
                        
                        m2.metric("Average Score", f"{stats['average_score']:.1f}%")
                        
                        if stats['weak_areas']:
                            with m3:
                                st.write("**Weakest Areas:**")
                                for wa in stats['weak_areas'][:2]:
                                    st.write(f"• {wa['skill']}: {wa['average']:.1f}")
                        
                        # All participants table
                        st.markdown("---")
                        st.subheader("👥 All Participants")
                        
                        rows = []
                        for p in stats['participants']:
                            row = {
                                "Name": p['name'],
                                "Email": p['email'] or "—",
                                "Total Score": f"{p['total_score']:.1f}%",
                                "Completed": p['completed_at'] or "—"  #v2upgrades
                            }
                            # Add skill scores with case-insensitive matching
                            if p.get('scores'):
                                scores_lower = {k.lower(): v for k, v in p['scores'].items()}
                                for skill in test['rubric'].keys():
                                    # Try exact match first, then case-insensitive
                                    score = p['scores'].get(skill)
                                    if score is None:
                                        score = scores_lower.get(skill.lower(), 0)
                                    row[skill] = score
                            rows.append(row)
                        
                        df = pd.DataFrame(rows)
                        st.dataframe(
                            df,
                            use_container_width=True,
                            height=60 + len(rows) * 40,
                            hide_index=True
                        )
                        
                        # Individual participant selector
                        st.markdown("---")
                        st.subheader("🔍 View Individual Details")
                        
                        participant_options = [
                            f"{p['name']} ({p['total_score']:.1f}%)"
                            for p in stats['participants']
                        ]
                        
                        selected_name = st.selectbox(
                            "Select participant:",
                            options=participant_options,
                            key=f"sel_{test['test_code']}"
                        )
                        
                        selected_idx = participant_options.index(selected_name)
                        p = stats['participants'][selected_idx]
                        
                        # Show selected participant details
                        st.markdown("---")
                        
                        # Two column layout
                        detail_col1, detail_col2 = st.columns([1, 1])
                        
                        with detail_col1:
                            st.markdown("#### 👤 Participant Info")
                            st.write(f"**Name:** {p['name']}")
                            st.write(f"**Email:** {p['email'] or '—'}")
                            st.write(f"**Total Score:** {p['total_score']:.1f}%")
                            st.write(f"**Completed:** {p['completed_at'] or '—'}")  #v2upgrades
                            
                            st.markdown("#### 📊 Skill Scores")
                            if p.get('scores'):
                                # Create case-insensitive lookup
                                scores_lower = {k.lower(): v for k, v in p['scores'].items()}
                                
                                for skill in test['rubric'].keys():
                                    # Try exact match first, then case-insensitive
                                    score = p['scores'].get(skill)
                                    if score is None:
                                        score = scores_lower.get(skill.lower(), 0)
                                    
                                    max_pts = test['rubric'][skill]
                                    pct = int((score / max_pts) * 100) if max_pts > 0 else 0
                                    
                                    if pct >= 70:
                                        icon = "🟢"
                                    elif pct >= 50:
                                        icon = "🟡"
                                    else:
                                        icon = "🔴"
                                    
                                    st.write(f"{icon} **{skill}:** {score}/{max_pts} ({pct}%)")
                            
                            # Retake control
                            st.markdown("---")
                            st.markdown("#### 🔄 Retake Control")
                            pid = p.get('id')
                            if pid:
                                if st.button(
                                    f"✅ Approve Retake",
                                    key=f"retake_{pid}",
                                    help=f"Allow {p['name']} to take the test again"
                                ):
                                    rr = requests.post(f"{API_URL}/participant/approve-retake/{pid}")
                                    if rr.status_code == 200:
                                        st.success(f"✅ Retake approved for {p['name']}!")
                                    else:
                                        st.error("Failed to approve retake")
                        
                        with detail_col2:
                            st.markdown("#### 📝 Transcript")
                            if p.get('transcript'):
                                st.text_area(
                                    "Response",
                                    value=p['transcript'],
                                    height=150,
                                    disabled=True,
                                    label_visibility="collapsed"
                                )
                                st.caption(f"Word count: {len(p['transcript'].split())}")
                            else:
                                st.write("_No transcript available_")
                            
                            st.markdown("#### 🎙️ Audio Analysis")
                            # Audio analysis isn't in the response, so check if it exists
                            st.caption("Audio metrics are shown in the improvements section")
                        
                        # Feedback section
                        st.markdown("---")
                        
                        feedback_col1, feedback_col2 = st.columns(2)
                        
                        with feedback_col1:
                            st.markdown("### ✅ Strengths")
                            if p.get('strengths'):
                                render_feedback(p['strengths'], "green")
                            else:
                                st.write("_No strengths recorded_")
                        
                        with feedback_col2:
                            st.markdown("### 💡 Areas for Improvement")
                            if p.get('improvements'):
                                import re  #v2upgrades
                                # Split off score justifications if present
                                improvements = p['improvements']
                                main_improvements = improvements  #v2upgrades
                                justifications = ""  #v2upgrades

                                if re.search(r"(?i)\*{0,2}\s*Score\s*Justifications\s*:\s*\*{0,2}", improvements):  #v2upgrades
                                    parts = re.split(r"(?i)\*{0,2}\s*Score\s*Justifications\s*:\s*\*{0,2}", improvements, maxsplit=1)  #v2upgrades
                                    main_improvements = parts[0]  #v2upgrades
                                    justifications = parts[1] if len(parts) > 1 else ""  #v2upgrades
                                elif re.search(r"(?i)\*{0,2}\s*Skill\s*Feedback\s*:\s*\*{0,2}", improvements):  #v2upgrades
                                    parts = re.split(r"(?i)\*{0,2}\s*Skill\s*Feedback\s*:\s*\*{0,2}", improvements, maxsplit=1)  #v2upgrades
                                    main_improvements = parts[0]  #v2upgrades
                                    justifications = parts[1] if len(parts) > 1 else ""  #v2upgrades

                                main_improvements = re.sub(r"(?im)^\s*\*{0,2}\s*Skill\s*Feedback\s*:?\s*\*{0,2}\s*$", "", main_improvements).strip()  #v2upgrades
                                if main_improvements:  #v2upgrades
                                    render_feedback(main_improvements, "orange")  #v2upgrades

                                if justifications.strip():  #v2upgrades
                                    st.markdown("---")  #v2upgrades
                                    st.markdown("### 📊 Skill Feedback")  #v2upgrades
                                    render_skill_feedback(justifications)  #v2upgrades
                            else:
                                st.write("_No improvements recorded_")
                        
                        # Download report button
                        st.markdown("---")
                        st.markdown("### 📥 Download Report")
                        
                        download_col1, download_col2 = st.columns([1, 2])
                        with download_col1:
                            dl_url = f"/api/dashboard/download-report/{test['test_code']}"
                            st.markdown(f"[📥 **Download Excel Report**]({dl_url})")
                        with download_col2:
                            st.caption(
                                f"Complete report with all {stats['total_participants']} "
                                "participant(s) including scores, transcripts, and feedback"
                            )
                    except Exception as e:
                        st.error(f"Error loading test data: {str(e)}")
                        import traceback
                        st.caption(f"Details: {traceback.format_exc()}")

if __name__ == "__main__":
    main()
