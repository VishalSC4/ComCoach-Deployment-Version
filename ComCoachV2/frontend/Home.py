from PIL import Image
import streamlit as st
from pathlib import Path

# --- CONFIG ---
st.set_page_config(
    page_title="ComCoach AI",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- LOAD LOGO ---
logo_path = Path(__file__).parent / "assets" / "UNext_logo.png"

if logo_path.exists():
    logo = Image.open(logo_path)
    st.image(logo, width=250)

# --- MAIN APP ---
def main():
    st.title("🎤 ComCoach AI")
    st.subheader("AI-Powered Communication Evaluation System")

    st.markdown("---")

    col1, col2 = st.columns(2)

    # ---------------- TRAINER ----------------
    with col1:
        st.header("👨‍🏫 For Trainers")
        st.write("""
        - Create custom communication tests  
        - Define evaluation rubrics  
        - View participant results  
        - Download analytics reports  
        """)

        if st.button("Go to Trainer Dashboard", use_container_width=True):
            st.switch_page("pages/trainer_dashboard.py")

    # ---------------- PARTICIPANT ----------------
    with col2:
        st.header("👥 For Participants")
        st.write("""
        - Take communication tests  
        - Record your responses  
        - Get instant AI feedback  
        - See detailed scores  
        """)

        if st.button("Go to Participant Portal", use_container_width=True):
            st.switch_page("pages/participant_portal.py")

    # ---------------- ADMIN ----------------
    if st.session_state.get("trainer_role") == "admin":
        st.markdown("---")
        if st.button("🛡 Go to Admin Panel"):
            st.switch_page("pages/admin_dashboard.py")

    # ---------------- INFO ----------------
    st.markdown("---")
    st.info(
        "💡 **How it works:** Trainers create tests with custom scenarios and rubrics. "
        "Participants record their responses, and our AI evaluates them instantly using advanced speech recognition and NLP."
    )


if __name__ == "__main__":
    main()