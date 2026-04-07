import base64
from ctypes.util import test
import os
import streamlit as st
import requests
import pandas as pd
from pathlib import Path
from PIL import Image


API_URL = os.getenv("COMCOACH_API_URL", "http://localhost:8000").rstrip("/")

#st.set_page_config(page_title="Participant Portal", page_icon="🎤", layout="wide")

logo_path = Path(__file__).parent.parent / "assets" / "UNext_Logo.png"

st.set_page_config(
    page_title="Participant Portal - ComCoach AI",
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

# ── ADD THIS FUNCTION HERE ───────────────────────────────────
def render_feedback(text: str, color: str):
    """Render numbered feedback points as styled cards."""
    import re
    
    # Parse numbered lines
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    bg_color = "#e8f5e9" if color == "green" else "#fff3e0"
    border_color = "#4caf50" if color == "green" else "#ff9800"
    
    for line in lines:
        line = line.replace("**", "").replace("__", "")  #v2upgrades        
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

def get_test_info(test_code):
    response = requests.get(f"{API_URL}/participant/test/{test_code}")
    return response


def start_test(test_code, name, email):
    response = requests.post(
        f"{API_URL}/participant/start",
        data={"test_code": test_code, "name": name, "email": email}
    )
    return response


def main():
    st.title("🎤 Participant Portal")

    if 'participant_id' not in st.session_state:
        st.session_state.participant_id = None
        st.session_state.test_code = None #v2upgrades
        st.session_state.test_info = None
        st.session_state.result = None
        st.session_state.show_result = False
        st.session_state.audio_bytes = None

    # ── Step 1: Enter test code ──────────────────────────────
    if st.session_state.participant_id is None:
        st.subheader("Enter Test Code")

        test_code = st.text_input("Test Code", placeholder="e.g., abc123XYZ")

        if test_code:
            response = get_test_info(test_code)
            if response.status_code == 200:
                test_info = response.json()
                st.session_state.test_info = test_info

                st.success("✅ Test found!")
                st.info(f"**Test Title:** {test_info.get('test_title', test_info.get('training_name', ''))}")  #v2upgrades                
                #st.info(f"**Training:** {test_info['training_name']}")
                st.write(f"**Difficulty:** {test_info['difficulty_level']}")

                st.subheader("Register")
                name = st.text_input("Your Full Name")
                email = st.text_input("Email")

                if st.button("Start Test", type="primary"):
                    if name:
                        resp = start_test(test_code, name, email)
                        if resp.status_code == 200:
                            data = resp.json()
                            st.session_state.participant_id = data['participant_id']
                            st.rerun()
                    else:
                        st.warning("Please enter your name")
            else:
                st.error("Invalid test code. Please check and try again.")

    # ── Step 2: Scenario + Record ─────────────────────────────
    elif not st.session_state.show_result:
        test_info = st.session_state.test_info

        #st.success(f"**Training:** {test_info['training_name']}")
        st.success(f"**Test Title:** {test_info.get('test_title', test_info.get('training_name', ''))}")  #v2upgrades

        st.markdown("""
        <div style="
            background: #f8f9fa;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 14px;
        ">
            <h5 style="margin:0 0 8px 0; color:#333; font-size:16px;">How to Record:</h5>
            <ol style="margin:0; padding-left:18px; color:#555; line-height:1.6; font-size:13px;">
                <li><b>Click the blue microphone below</b> → It turns <span style="color:#ffa726; font-weight:700;">YELLOW</span> (recording starts)</li>
                <li><b>Speak your answer clearly</b> into your device microphone</li>
                <li><b>Click the yellow microphone</b> → It turns <span style="color:#42a5f5; font-weight:700;">BLUE</span> again (recording stops)</li>
                <li><b>Please wait for few seconds after the recording stops, the audio bar will appear</li>
                <li><b>Click "Submit Response"</b> to get your evaluation</li>
                <li style="color:#00008b;"><b>Post submission, Please wait as the tool will take some time to analyze your audio submission</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("📝 Your Scenario")
        st.info(test_info['scenario'])

        # Mic status indicator
        st.markdown("---")
        st.subheader("🎤 Submit Your Response")


        # Tab switching detection (basic)
        st.markdown("""
        <script>
        document.addEventListener("visibilitychange", function() {
            if (document.hidden) {
                alert("Tab switching detected. This activity is monitored.");
            }
        });
        </script>
        """, unsafe_allow_html=True)

        # st.markdown("---")
        # st.subheader("📝 Your Scenario")
        # st.info(test_info['scenario'])

        # # Mic status indicator
        # st.markdown("---")
        # st.subheader("🎤 Submit Your Response")

        # # ── Simple mic instructions ──────────────────────────
        # st.markdown("""
        # <div style="
        #     background: #f8f9fa;
        #     border: 2px solid #e0e0e0;
        #     border-radius: 10px;
        #     padding: 16px 20px;
        #     margin-bottom: 20px;
        # ">
        #     <h4 style="margin:0 0 10px 0; color:#333;">🎤 How to Record:</h4>
        #     <ol style="margin:0; padding-left:20px; color:#555; line-height:1.8;">
        #         <li><b>Click the blue microphone below</b> → It turns <span style="color:#ffa726; font-weight:700;">YELLOW</span> (recording starts)</li>
        #         <li><b>Speak your answer clearly</b> into your device microphone</li>
        #         <li><b>Click the yellow microphone</b> → It turns <span style="color:#42a5f5; font-weight:700;">BLUE</span> again (recording stops)</li>
        #         <li><b>Click "Submit Response"</b> to get your evaluation</li>
        #     </ol>
        #     <p style="margin:8px 0 0 0; font-size:13px; color:#666;">
        #         💡 <b>Tip:</b> Blue = Off | Yellow = Recording | Blue again = Stopped
        #     </p>
        # </div>
        # """, unsafe_allow_html=True)

        try:
            from audio_recorder_streamlit import audio_recorder

            audio_bytes = audio_recorder(
                text="",
                recording_color="#ffa726",  # Yellow when recording
                neutral_color="#42a5f5",    # Blue when idle
                icon_name="microphone",
                icon_size="3x",
                pause_threshold=3.0,
            )

            if audio_bytes and audio_bytes != st.session_state.audio_bytes:
                st.session_state.audio_bytes = audio_bytes
                st.rerun()

            if st.session_state.audio_bytes:
                st.success("✅ Recording captured! Review it below:")
                st.audio(st.session_state.audio_bytes, format="audio/wav")
                
                if st.button("🚀 Submit Response", type="primary", use_container_width=True):
                    # ... submission code
                    with st.spinner("🎙️ Analyzing your speech... please wait..."):
                        response = requests.post(
                            f"{API_URL}/participant/submit-audio/{st.session_state.participant_id}",
                            files={"audio_file": ("recording.wav", audio_bytes, "audio/wav")}
                        )

                        if response.status_code == 200:
                            st.session_state.result = response.json()
                            st.session_state.show_result = True
                            st.rerun()
                        else:
                            st.error(f"Submission failed: {response.text}")

        except ImportError:
            # Fallback: file upload
            st.warning("⚠️ Browser recorder not available. Upload an audio file:")
            audio_file = st.file_uploader(
                "Upload audio response",
                type=['wav', 'mp3', 'ogg', 'm4a', 'webm', 'aac'],
                help="Record on your device and upload here"
            )

            if audio_file is not None:
                st.audio(audio_file)

                if st.button("🚀 Submit Response", type="primary", use_container_width=True):
                    with st.spinner("🎙️ Analyzing your speech... please wait..."):
                        audio_file.seek(0)
                        response = requests.post(
                            f"{API_URL}/participant/submit-audio/{st.session_state.participant_id}",
                            files={"audio_file": audio_file}
                        )

                        if response.status_code == 200:
                            st.session_state.result = response.json()
                            st.session_state.show_result = True
                            st.rerun()
                        else:
                            st.error(f"Submission failed: {response.text}")

    # ── Step 3: Show Results ──────────────────────────────────
    # else:
    #     result = st.session_state.result
    #     st.subheader("📊 Your Evaluation Report")
    #     st.success(" **Evaluation Complete!** Your response is recorded.")
    #     st.info(" Review your personalized feedback below. " )
    else:
        result = st.session_state.result
        
        st.subheader("📊 Your Feedback Report")
        
        st.success("✅ **Evaluation Complete!** Your response is recorded.")
        st.info(
            "💡 Review your personalized feedback below. "
        )
     
        # ── Strengths & Improvements ──────────────────────────
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### ✅ Strengths")
            render_feedback(result.get('strengths', ''), 'green')
        
        # with col2:
        #     st.markdown("### 💡 Areas for Improvement")
        #     render_feedback(result.get('improvements', ''), 'orange')
        with col2:
            st.markdown("### 💡 Areas for Improvement")
            if result.get('improvements'):  #v2upgrades
                import re  #v2upgrades
                improvements = result.get('improvements', '')  #v2upgrades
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
            else:  #v2upgrades
                st.write("_No improvements recorded_")  #v2upgrades

        # ── Retake option ─────────────────────────────────────
        st.markdown("---")
        st.error(
            "⛔ **Test completed.**  \n"
            "You cannot retake this test without trainer approval.  \n"
            "Contact your trainer to unlock a new attempt."
        )
        if st.button("🔄 Check Retake Approval"):
            r = requests.get(
                f"{API_URL}/participant/retake-status/"
                f"{st.session_state.get('participant_id', 0)}"
            )
            if r.status_code == 200 and r.json().get("retake_allowed"):
                st.success("✅ Retake approved! Please refresh the page.")
            else:
                st.warning("⏳ Not yet approved. Ask your trainer.")

if __name__ == "__main__":
    main()
